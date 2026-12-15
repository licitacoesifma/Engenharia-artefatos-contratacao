"""PDFs do DFD e da ata de elicitação (Etapa 2), com o mesmo cabeçalho IFMA do DRC.

Como no DRC, o PDF para assinatura não é bloqueado: se houver problemas críticos de
validação, o documento sai com a seção "Pendências na data da emissão".
"""
from __future__ import annotations

from datetime import datetime

from fpdf.enums import XPos, YPos

from .pdf_drc import (
    AZUL, CINZA, CINZA_CLARO, MODO_ASSINATURA, MODO_RASCUNHO, NAO_INFORMADO, PDFDRC,
)
from .processo import (
    CAMPOS_DFD, COLUNAS_ITENS_DFD, IDENTIFICACAO_DFD, SECOES_ATA, brl, hash_processo,
    normalizar_ata, normalizar_dfd, normalizar_processo, total_itens_dfd, validar_ata, validar_dfd,
)


class PDFDocumento(PDFDRC):
    def __init__(self, modo: str, subtitulo: str, rodape: str, hash_: str):
        super().__init__({"identificacao": {}}, modo)
        self.subtitulo_cabecalho = subtitulo
        self.rodape = rodape
        self.hash = hash_

    def header(self):
        super().header()

    # o cabeçalho do DRC escreve o subtítulo fixo; redesenhamos a faixa com o subtítulo do documento
    def _faixa(self):
        pass

    def footer(self):
        if self.modo == MODO_RASCUNHO:
            self._marca_dagua()
        self.set_y(-15)
        self.set_draw_color(47, 158, 65)
        self.line(15, self.get_y(), 195, self.get_y())
        self.set_font("DejaVu", "", 7.5)
        self.set_text_color(*CINZA)
        rotulo = "RASCUNHO — não vale como versão assinada" if self.modo == MODO_RASCUNHO else "Versão para assinatura"
        self.cell(120, 6, f"{self.rodape} · hash {self.hash} · {rotulo}")
        self.cell(0, 6, f"Página {self.page_no()} de {{nb}}", align="R")
        self.set_text_color(0, 0, 0)

    def tabela_livre(self, colunas: list[tuple[str, str]], linhas: list[dict], larguras=None, vazio="Nenhum registro."):
        if not linhas:
            self.set_font("DejaVu", "", 9)
            self.set_text_color(*CINZA)
            self.cell(0, 5, vazio, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            self.set_text_color(0, 0, 0)
            self.ln(1)
            return
        util = self.w - self.l_margin - self.r_margin
        larguras = larguras or [1] * len(colunas)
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
                    r.cell(str(linha.get(c, "") or ""))
        self.ln(1.5)

    def pares(self, pares: list[tuple[str, str]]):
        with self.table(col_widths=(60, 120), first_row_as_headings=False, line_height=4.5,
                        text_align="LEFT") as t:
            for k, v in pares:
                r = t.row()
                r.cell(k)
                r.cell(v or NAO_INFORMADO)


def _cabecalho_subtitulo(pdf: PDFDocumento):
    # cobre o subtítulo padrão do DRC com o subtítulo deste documento
    pdf.set_fill_color(47, 158, 65)
    pdf.rect(0, 8.5, 210, 7, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("DejaVu", "", 8.5)
    pdf.set_xy(15, 9)
    pdf.cell(0, 5, pdf.subtitulo_cabecalho)
    pdf.set_text_color(0, 0, 0)
    pdf.set_y(30)


_header_original = PDFDRC.header


def _header_doc(self):
    _header_original(self)
    _cabecalho_subtitulo(self)


PDFDocumento.header = _header_doc


def _titulo(pdf, titulo, subtitulo, modo, problemas):
    pdf.set_font("DejaVu", "B", 15)
    pdf.set_text_color(*AZUL)
    pdf.multi_cell(0, 7, titulo, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("DejaVu", "B", 12)
    pdf.multi_cell(0, 6, subtitulo or "(sem identificação)", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    if modo == MODO_RASCUNHO:
        pdf.set_fill_color(255, 243, 205)
        pdf.set_font("DejaVu", "B", 9)
        n = len([p for p in problemas if p["gravidade"] == "critico"])
        msg = "RASCUNHO — documento de trabalho, não destinado à assinatura."
        if n:
            msg += f" Há {n} pendência(s) crítica(s) de validação."
        pdf.multi_cell(0, 6, msg, fill=True, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)


def _pendencias_emissao(pdf, crit):
    pdf.titulo_secao("Pendências na data da emissão")
    pdf.set_font("DejaVu", "", 8.5)
    pdf.multi_cell(0, 4.5, f"Na data da emissão deste documento, a validação apontava {len(crit)} problema(s) crítico(s):",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(0.5)
    for i, p in enumerate(crit, 1):
        pdf.multi_cell(0, 4.5, f"{i}. {p['secao']} — {p['mensagem']}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(1.5)


def _assinaturas(pdf, participantes, modo):
    participantes = [p for p in participantes if p.get("nome")]
    altura_bloco = 30
    necessario = 14 + altura_bloco * max(1, (len(participantes) + 1) // 2)
    if pdf.get_y() + necessario > pdf.h - 20:
        pdf.add_page()
    pdf.titulo_secao("Assinaturas")
    pdf.set_font("DejaVu", "", 8.5)
    texto = ("Ao assinar, os participantes confirmam o conteúdo deste documento, identificado pelo hash "
             f"{pdf.hash}.")
    if modo == MODO_RASCUNHO:
        texto = "RASCUNHO — quadro apenas ilustrativo; use a versão para assinatura."
    pdf.multi_cell(0, 4.5, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    if not participantes:
        participantes = [{"papel": "", "nome": "", "cargo": "", "data": ""}]
    col_w, gap, x0 = 85, 10, pdf.l_margin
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
            pdf.cell(col_w, 4, " — ".join(v for v in (part.get("papel"), part.get("cargo")) if v) or "Cargo/papel", align="C")
            pdf.set_xy(x, y + 21)
            pdf.set_text_color(*CINZA)
            pdf.cell(col_w, 4, f"Data: {part.get('data') or '____/____/________'}", align="C")
            pdf.set_text_color(0, 0, 0)
        pdf.set_y(y + altura_bloco)
        i += 2


def _checar_modo(modo):
    if modo not in (MODO_RASCUNHO, MODO_ASSINATURA):
        raise ValueError(f"Modo desconhecido: {modo}")


def gerar_pdf_dfd(proc: dict, modo: str = MODO_RASCUNHO) -> bytes:
    _checar_modo(modo)
    proc = normalizar_processo(proc)
    dfd = proc["dfd"]
    problemas = validar_dfd(dfd)
    crit = [p for p in problemas if p["gravidade"] == "critico"]
    h = hash_processo({k: v for k, v in dfd.items()})
    numero = dfd.get("numero") or "s/n"
    pdf = PDFDocumento(modo, "Engenharia de Artefatos de Contratação · Documento de Formalização da Demanda (DFD)",
                       f"DFD {numero}", h)
    pdf.set_title("DFD — " + (dfd.get("descricao_objeto") or "sem descrição"))
    pdf.set_creator("Engenharia de Artefatos de Contratação — IFMA (piloto)")
    pdf.add_page()
    _titulo(pdf, "Documento de Formalização da Demanda (DFD)", dfd.get("descricao_objeto"), modo, problemas)
    pdf.pares([("Hash do conteúdo", h), ("Gerado em", datetime.now().strftime("%d/%m/%Y %H:%M"))]
              + [(r, dfd.get(c, "")) for c, r in IDENTIFICACAO_DFD])
    pdf.set_font("DejaVu", "", 7.8)
    pdf.set_text_color(*CINZA)
    pdf.multi_cell(0, 4, "Conteúdo organizado conforme o art. 8º do Decreto nº 10.947/2022. Documento de trabalho do "
                         "piloto; o DFD oficial é registrado no sistema do Plano de Contratações Anual (PGC/Compras.gov.br).",
                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)

    pdf.titulo_secao("Informações do DFD (Decreto nº 10.947/2022, art. 8º)")
    for c, inciso, rotulo, obrig in CAMPOS_DFD:
        pdf.campo(f"{inciso} — {rotulo}" + (" *" if obrig else ""), dfd.get(c, ""))

    pdf.titulo_secao("Materiais e serviços (CATMAT/CATSER)")
    pdf.tabela_livre(COLUNAS_ITENS_DFD, dfd["itens"], [1.1, 1.2, 1.4, 3.0, 1.2, 1.0, 1.2])
    total = total_itens_dfd(dfd)
    if total is not None:
        pdf.campo("Total dos itens", brl(total))

    pdf.titulo_secao("Responsáveis")
    pdf.tabela_livre([("nome", "Nome"), ("cargo", "Cargo/função"), ("area", "Área")], dfd["responsaveis"], [3, 3, 3])

    if modo == MODO_ASSINATURA and crit:
        _pendencias_emissao(pdf, crit)
    _assinaturas(pdf, dfd["participantes"], modo)
    return bytes(pdf.output())


def gerar_pdf_ata(proc: dict, modo: str = MODO_RASCUNHO) -> bytes:
    _checar_modo(modo)
    proc = normalizar_processo(proc)
    ata = proc["ata"]
    problemas = validar_ata(proc)
    crit = [p for p in problemas if p["gravidade"] == "critico"]
    h = hash_processo(ata)
    pdf = PDFDocumento(modo, "Engenharia de Artefatos de Contratação · Ata de Elicitação",
                       "Ata de elicitação" + (f" de {ata['data']}" if ata["data"] else ""), h)
    pdf.set_title("Ata de elicitação — " + (ata.get("objeto") or "sem objeto"))
    pdf.set_creator("Engenharia de Artefatos de Contratação — IFMA (piloto)")
    pdf.add_page()
    _titulo(pdf, "Ata de Elicitação", ata.get("objeto"), modo, problemas)
    pdf.pares([
        ("Data", ata["data"]), ("Demandante", ata["demandante"]), ("Unidade", ata["unidade"]),
        ("Entrevistador", ata["entrevistador"]), ("DFD/PCA", ata["dfd_pca"]),
        ("Hash do conteúdo", h), ("Gerado em", datetime.now().strftime("%d/%m/%Y %H:%M")),
    ])
    pdf.ln(1)
    pdf.set_font("DejaVu", "", 7.8)
    pdf.set_text_color(*CINZA)
    pdf.multi_cell(0, 4, "A ata registra o que foi dito pelo demandante, sem interpretação (roteiro de elicitação, regra 3). "
                         "Documento de trabalho do método.", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)

    for c, rotulo in SECOES_ATA:
        pdf.titulo_secao(rotulo)
        pdf.campo("", ata.get(c, ""))
    pdf.titulo_secao("Sinais de alerta observados")
    pdf.campo("", ata.get("sinais") or "Nenhum sinal de alerta registrado.")
    pdf.titulo_secao("Pendências")
    pdf.campo("", ata.get("pendencias") or "Nenhuma pendência registrada.")
    pdf.titulo_secao("Validação do demandante")
    pdf.paragrafo("O demandante confirma que o registro acima corresponde ao que foi dito na entrevista.")
    pdf.campo("Registro da validação", ata.get("validacao", ""))

    if modo == MODO_ASSINATURA and crit:
        _pendencias_emissao(pdf, crit)
    _assinaturas(pdf, ata["participantes"], modo)
    return bytes(pdf.output())
