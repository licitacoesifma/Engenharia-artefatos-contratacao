"""Geração do PDF do DRC com fpdf2 (Python puro; funciona no Streamlit Cloud sem LibreOffice)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from .modelo import TABELAS, hash_conteudo, normalizar
from .validacao import criticos, validar

PASTA_FONTES = Path(__file__).resolve().parent / "fonts"

VERDE = (47, 158, 65)     # IFMA Pantone 362 C
VERMELHO = (205, 25, 30)  # IFMA Pantone 187 C
AZUL = (45, 45, 135)
CINZA = (90, 90, 90)
CINZA_CLARO = (235, 240, 235)

# Bloqueio da versão para assinatura quando há problemas críticos de validação.
# False (padrão do piloto): o PDF é gerado mesmo com problemas críticos e, nesse caso,
# recebe a seção "Pendências na data da emissão". True: o gerador recusa a versão para
# assinatura enquanto houver problema crítico.
BLOQUEAR_PDF_COM_CRITICOS = False

MODO_RASCUNHO = "rascunho"
MODO_ASSINATURA = "assinatura"

NAO_INFORMADO = "— não informado —"


class AssinaturaBloqueada(Exception):
    """Tentativa de gerar a versão para assinatura com problemas críticos."""

    def __init__(self, problemas):
        super().__init__("Há problemas críticos; a versão para assinatura está bloqueada.")
        self.problemas = problemas


class PDFDRC(FPDF):
    def __init__(self, drc: dict, modo: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.drc = drc
        self.modo = modo
        self.hash = hash_conteudo(drc)
        self.add_font("DejaVu", "", str(PASTA_FONTES / "DejaVuSans.ttf"))
        self.add_font("DejaVu", "B", str(PASTA_FONTES / "DejaVuSans-Bold.ttf"))
        self.set_margins(15, 30, 15)
        self.set_auto_page_break(True, margin=20)
        self.alias_nb_pages()

    # ---------- cabeçalho e rodapé ----------
    def header(self):
        self.set_fill_color(*VERDE)
        self.rect(0, 0, 210, 16, style="F")
        self.set_fill_color(*VERMELHO)
        self.rect(0, 16, 210, 1.5, style="F")
        self.set_text_color(255, 255, 255)
        self.set_font("DejaVu", "B", 11)
        self.set_xy(15, 3)
        self.cell(0, 5.5, "INSTITUTO FEDERAL DE EDUCAÇÃO, CIÊNCIA E TECNOLOGIA DO MARANHÃO — IFMA",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("DejaVu", "", 8.5)
        self.set_x(15)
        self.cell(0, 5, "Engenharia de Artefatos de Contratação · Documento de Requisitos da Contratação (DRC)")
        self.set_text_color(0, 0, 0)
        self.set_y(30)

    def _marca_dagua(self):
        with self.rotation(45, 105, 150):
            self.set_font("DejaVu", "B", 70)
            self.set_text_color(205, 205, 205)
            largura = self.get_string_width("RASCUNHO")
            self.text(105 - largura / 2, 160, "RASCUNHO")
        self.set_text_color(0, 0, 0)

    def footer(self):
        # marca d'água desenhada no rodapé (chamado ao fechar a página), por cima do conteúdo,
        # com transparência para não atrapalhar a leitura
        if self.modo == MODO_RASCUNHO:
            self._marca_dagua()
        self.set_y(-15)
        self.set_draw_color(*VERDE)
        self.line(15, self.get_y(), 195, self.get_y())
        self.set_font("DejaVu", "", 7.5)
        self.set_text_color(*CINZA)
        ident = self.drc["identificacao"]
        rotulo = "RASCUNHO — não vale como versão assinada" if self.modo == MODO_RASCUNHO else "Versão para assinatura"
        self.cell(90, 6, f"DRC versão {numero_versao(ident.get('versao_drc'))} · hash {self.hash} · {rotulo}")
        self.cell(0, 6, f"Página {self.page_no()} de {{nb}}", align="R")
        self.set_text_color(0, 0, 0)

    # ---------- blocos ----------
    def titulo_secao(self, texto: str):
        if self.get_y() > 250:
            self.add_page()
        self.ln(2)
        self.set_fill_color(*CINZA_CLARO)
        self.set_text_color(*AZUL)
        self.set_font("DejaVu", "B", 11)
        self.cell(0, 7, "  " + texto, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.ln(1.5)

    def subtitulo(self, texto: str):
        self.set_font("DejaVu", "B", 9.5)
        self.set_text_color(*VERDE)
        self.cell(0, 6, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)

    def campo(self, rotulo: str, valor: str):
        self.set_font("DejaVu", "B", 9)
        self.cell(0, 5, rotulo, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font("DejaVu", "", 9)
        if valor:
            self.multi_cell(0, 4.8, valor, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        else:
            self.set_text_color(*CINZA)
            self.multi_cell(0, 4.8, NAO_INFORMADO, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_text_color(0, 0, 0)
        self.ln(1)

    def paragrafo(self, texto: str, italico=False):
        self.set_font("DejaVu", "", 9)
        self.multi_cell(0, 4.8, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def tabela(self, tabela: str, larguras: list[float] | None = None, vazio="Nenhum registro."):
        _, colunas = TABELAS[tabela]
        linhas = self.drc.get(tabela, [])
        if not linhas:
            self.set_font("DejaVu", "", 9)
            self.set_text_color(*CINZA)
            self.cell(0, 5, vazio, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_text_color(0, 0, 0)
            self.ln(1)
            return
        util = self.w - self.l_margin - self.r_margin
        if larguras is None:
            larguras = [1] * len(colunas)
        total = sum(larguras)
        larguras = [util * w / total for w in larguras]
        self.set_font("DejaVu", "", 7.8)
        with self.table(col_widths=tuple(larguras), text_align="LEFT", line_height=4.2,
                        headings_style=self._estilo_cabecalho(), padding=1) as t:
            cab = t.row()
            for _, rotulo in colunas:
                cab.cell(rotulo)
            for linha in linhas:
                r = t.row()
                for c, _ in colunas:
                    r.cell(linha.get(c, "") or "")
        self.ln(1.5)

    def _estilo_cabecalho(self):
        from fpdf.fonts import FontFace
        return FontFace(emphasis="BOLD", fill_color=CINZA_CLARO, color=AZUL)


def numero_versao(valor: str | None) -> str:
    """Só o número da versão do DRC: '0.1 — rascunho' -> '0.1'."""
    v = (valor or "").strip()
    if not v:
        return "—"
    for sep in ("—", "–", "-", " "):
        if sep in v:
            v = v.split(sep, 1)[0].strip()
    return v or "—"


def _data_br(ident: dict) -> str:
    return ident.get("data") or datetime.now().strftime("%d/%m/%Y")


def gerar_pdf(drc_bruto: dict, modo: str = MODO_RASCUNHO) -> bytes:
    """Gera o PDF do DRC. modo = 'rascunho' (com marca d'água) ou 'assinatura'.

    Se BLOQUEAR_PDF_COM_CRITICOS for True, levanta AssinaturaBloqueada quando
    modo == 'assinatura' e houver problema crítico. Se for False, gera o PDF mesmo
    assim e acrescenta a seção "Pendências na data da emissão" (sem marca RASCUNHO).
    """
    if modo not in (MODO_RASCUNHO, MODO_ASSINATURA):
        raise ValueError(f"Modo desconhecido: {modo}")
    drc = normalizar(drc_bruto)
    problemas = validar(drc)
    crit = criticos(problemas)
    if modo == MODO_ASSINATURA and crit and BLOQUEAR_PDF_COM_CRITICOS:
        raise AssinaturaBloqueada(crit)

    pdf = PDFDRC(drc, modo)
    pdf.set_title(f"DRC — {drc['identificacao'].get('nome') or 'sem nome'}")
    pdf.set_creator("Engenharia de Artefatos de Contratação — IFMA (piloto)")
    pdf.add_page()
    ident = drc["identificacao"]

    # Título e identificação da versão
    pdf.set_font("DejaVu", "B", 15)
    pdf.set_text_color(*AZUL)
    pdf.multi_cell(0, 7, "Documento de Requisitos da Contratação (DRC)", align="C",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("DejaVu", "B", 12)
    pdf.multi_cell(0, 6, ident.get("nome") or "(necessidade sem nome)", align="C",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    if modo == MODO_RASCUNHO:
        pdf.set_fill_color(255, 243, 205)
        pdf.set_font("DejaVu", "B", 9)
        n_crit = len(criticos(problemas))
        msg = "RASCUNHO — documento de trabalho, não destinado à assinatura."
        if n_crit:
            msg += f" Há {n_crit} pendência(s) crítica(s) de validação."
        pdf.multi_cell(0, 6, msg, fill=True, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)

    pdf.set_font("DejaVu", "", 9)
    info = [
        ("Versão do DRC", ident.get("versao_drc") or "—"),
        ("Data", _data_br(ident)),
        ("Hash do conteúdo", pdf.hash),
        ("Gerado em", datetime.now().strftime("%d/%m/%Y %H:%M")),
    ]
    with pdf.table(col_widths=(40, 140), first_row_as_headings=False, line_height=4.5,
                   text_align="LEFT") as t:
        for k, v in info:
            r = t.row()
            r.cell(k)
            r.cell(v)
    pdf.ln(1)
    pdf.set_font("DejaVu", "", 7.8)
    pdf.set_text_color(*CINZA)
    pdf.multi_cell(0, 4, "O hash identifica o conteúdo: dois PDFs com o mesmo hash têm o mesmo conteúdo. "
                         "Documento de trabalho do método; o DRC não substitui o ETP nem o TR, que são "
                         "elaborados nos sistemas oficiais (ETP Digital e TR Digital).",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)

    # Identificação
    pdf.titulo_secao("Identificação")
    with pdf.table(col_widths=(60, 120), first_row_as_headings=False, line_height=4.5,
                   text_align="LEFT") as t:
        from .modelo import CAMPOS_IDENTIFICACAO
        for c, rotulo, _ in CAMPOS_IDENTIFICACAO:
            if c in ("nome",):
                continue
            r = t.row()
            r.cell(rotulo)
            r.cell(ident.get(c) or NAO_INFORMADO)

    p = drc["problema"]
    pdf.titulo_secao("1. Problema e necessidade")
    from .modelo import CAMPOS_PROBLEMA
    for c, rotulo, _ in CAMPOS_PROBLEMA:
        pdf.campo(rotulo, p.get(c, ""))

    pdf.titulo_secao("2. Resultado esperado e critérios de aceitação")
    pdf.tabela("resultados", [0.8, 2.4, 1.6, 1.4, 2.0, 1.2])
    pdf.campo("Nível mínimo aceitável", drc["resultados_extra"].get("nivel_minimo", ""))

    pdf.titulo_secao("3. Requisitos")
    pdf.subtitulo("3.1 Requisitos funcionais — o que a solução deve entregar/fazer")
    pdf.tabela("requisitos_funcionais", [0.9, 2.6, 1.2, 1.7, 2.1, 1.15, 0.95])
    pdf.subtitulo("3.2 Requisitos não funcionais — como deve se comportar")
    pdf.tabela("requisitos_nao_funcionais", [0.9, 2.6, 1.2, 1.7, 2.1, 1.15, 0.95])
    pdf.subtitulo("3.3 Requisitos de conformidade — o que a norma exige")
    pdf.tabela("requisitos_conformidade", [0.9, 3.0, 2.2, 2.2])
    pdf.subtitulo("3.4 Exigências potencialmente restritivas")
    pdf.tabela("restritivas", [2.5, 2.2, 3.0], vazio="Nenhuma identificada.")

    q = drc["quantitativos_extra"]
    pdf.titulo_secao("4. Quantitativos e memória de cálculo")
    pdf.tabela("itens", [2.4, 1.0, 1.25, 3.05, 1.8])
    pdf.campo("Variação ao longo do ano/entre unidades", q.get("variacao", ""))
    pdf.campo("Entrega/execução", q.get("entrega", ""))
    pdf.campo("Contratações correlatas/interdependentes", q.get("correlatas", ""))

    pdf.titulo_secao("5. Alternativas consideradas")
    pdf.tabela("alternativas", [2.2, 1.3, 2.0, 2.0, 1.8])
    pdf.campo("Parcelamento", drc["alternativas_extra"].get("parcelamento", ""))

    pdf.titulo_secao("6. Restrições")
    pdf.tabela("restricoes", [3.0, 3.0, 2.0])

    e = drc["entrega"]
    pdf.titulo_secao("7. Condições de entrega e execução")
    from .modelo import CAMPOS_ENTREGA
    for c, rotulo, _ in CAMPOS_ENTREGA:
        pdf.campo(rotulo, e.get(c, ""))

    r_ = drc["riscos_extra"]
    pdf.titulo_secao("8. Riscos e providências prévias")
    pdf.tabela("riscos", [0.8, 2.5, 1.35, 0.95, 2.7, 1.4])
    pdf.campo("Providências antes do contrato", r_.get("providencias", ""))
    pdf.campo("Impactos ambientais e mitigação", r_.get("impactos_ambientais", ""))

    g = drc["gestao"]
    pdf.titulo_secao("9. Gestão, fiscalização e pagamento")
    from .modelo import CAMPOS_GESTAO
    for c, rotulo, _ in CAMPOS_GESTAO:
        pdf.campo(rotulo, g.get(c, ""))

    pdf.titulo_secao("10. Matriz de rastreabilidade")
    pdf.tabela("rastreabilidade", [1.8, 1.2, 1.2, 1.4, 1.4, 1.8])

    pdf.titulo_secao("11. Pendências")
    pdf.tabela("pendencias", [0.9, 3.6, 0.9, 1.6, 1.2, 1.2], vazio="Nenhuma pendência registrada.")

    pdf.titulo_secao("12. Validação e histórico de versões")
    pdf.paragrafo("Validação do demandante: confirmo que o problema, o resultado esperado e os requisitos "
                  "essenciais descritos neste DRC correspondem à necessidade da unidade.")
    if drc["validacao"].get("declaracao_demandante"):
        pdf.campo("Registro da validação", drc["validacao"]["declaracao_demandante"])
    pdf.subtitulo("Histórico de versões")
    pdf.tabela("historico", [0.8, 1.1, 3.0, 1.5, 1.6])

    if modo == MODO_ASSINATURA and crit:
        _secao_pendencias_emissao(pdf, crit)

    _quadro_assinaturas(pdf, drc, modo)
    return bytes(pdf.output())


def _secao_pendencias_emissao(pdf: PDFDRC, crit: list):
    pdf.titulo_secao("Pendências na data da emissão")
    pdf.set_font("DejaVu", "", 8.5)
    pdf.multi_cell(0, 4.5, "Na data da emissão deste documento, a validação do DRC apontava "
                   + str(len(crit)) + " problema(s) crítico(s):",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(0.5)
    pdf.set_font("DejaVu", "", 8.5)
    for i, p in enumerate(crit, 1):
        pdf.multi_cell(0, 4.5, str(i) + ". " + p["secao"] + " — " + p["mensagem"],
                       new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1.5)


def _quadro_assinaturas(pdf: PDFDRC, drc: dict, modo: str):
    participantes = [p for p in drc["participantes"] if p.get("nome")]
    altura_bloco = 30
    necessario = 14 + altura_bloco * max(1, (len(participantes) + 1) // 2)
    if pdf.get_y() + necessario > pdf.h - 20:
        pdf.add_page()
    pdf.titulo_secao("Assinaturas")
    pdf.set_font("DejaVu", "", 8.5)
    texto = ("Ao assinar, os participantes confirmam o conteúdo deste DRC, identificado pela versão e pelo "
             f"hash {pdf.hash}.")
    if modo == MODO_RASCUNHO:
        texto = "RASCUNHO — quadro apenas ilustrativo; use a versão para assinatura depois de resolver as pendências críticas."
    pdf.multi_cell(0, 4.5, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    if not participantes:
        participantes = [{"papel": "", "nome": "", "cargo": "", "data": ""}]

    col_w = 85
    gap = 10
    x0 = pdf.l_margin
    i = 0
    while i < len(participantes):
        if pdf.get_y() + altura_bloco > pdf.h - 20:
            pdf.add_page()
        y = pdf.get_y()
        for j in range(2):
            if i + j >= len(participantes):
                break
            part = participantes[i + j]
            x = x0 + j * (col_w + gap)
            pdf.set_draw_color(0, 0, 0)
            pdf.line(x, y + 12, x + col_w, y + 12)
            pdf.set_xy(x, y + 12.5)
            pdf.set_font("DejaVu", "B", 9)
            pdf.cell(col_w, 4.5, part.get("nome") or "Nome: ______________________", align="C")
            pdf.set_xy(x, y + 17)
            pdf.set_font("DejaVu", "", 8)
            papel_cargo = " — ".join(v for v in (part.get("papel"), part.get("cargo")) if v)
            pdf.cell(col_w, 4, papel_cargo or "Cargo/papel", align="C")
            pdf.set_xy(x, y + 21)
            pdf.set_text_color(*CINZA)
            pdf.cell(col_w, 4, f"Data: {part.get('data') or '____/____/________'}", align="C")
            pdf.set_text_color(0, 0, 0)
        pdf.set_y(y + altura_bloco)
        i += 2
