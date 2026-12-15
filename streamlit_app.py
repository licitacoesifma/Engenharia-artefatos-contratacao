"""Artefatos da contratação — Etapa 2 do piloto (DFD, triagem, entrevista, ata e DRC).

App Streamlit, sem banco de dados: tudo fica na sessão do navegador.
O processo inteiro é salvo em um único JSON (esquema 2), baixado e carregado depois.
Rascunhos da Etapa 1 (esquema 1, só o DRC) são migrados ao carregar.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.modelo import (  # noqa: E402
    IMPACTOS, NIVEIS, PAPEIS_PARTICIPANTE, PRIORIDADES, SITUACOES_PENDENCIA, SIM_NAO,
    STATUS_REQUISITO, TABELAS, TIPOS_CONTRATACAO, VERSOES_DRC, hash_conteudo, nome_arquivo, novo_drc,
)
from app.pdf_drc import (  # noqa: E402
    BLOQUEAR_PDF_COM_CRITICOS, MODO_ASSINATURA, MODO_RASCUNHO, AssinaturaBloqueada, gerar_pdf,
)
from app.processo import (  # noqa: E402
    ETAPAS, rotulo_etapa, hash_conteudo_processo, nome_arquivo_processo, novo_processo, processo_de_json, processo_para_json,
    progresso_entrevista,
)
from app.rascunho import RascunhoInvalido, de_json  # noqa: E402
from app.ui_etapa2 import navegacao_rodape, pagina_ata, pagina_dfd, pagina_entrevista, pagina_triagem, painel_gerar_drc  # noqa: E402
from app.validacao import avisos, criticos, validar  # noqa: E402

EXEMPLO_ETAPA1 = RAIZ / "exemplos" / "drc-exemplo-ficticio.json"
EXEMPLO = RAIZ / "exemplos" / "processo-exemplo-ficticio.json"
VERDE = "#2F9E41"

st.set_page_config(page_title="Artefatos de Contratação — IFMA", page_icon="📝", layout="wide")


# ---------------------------------------------------------------------------
# Estado
# ---------------------------------------------------------------------------
def _iniciar():
    ss = st.session_state
    if "proc" not in ss:
        ss["proc"] = novo_processo()
    ss["drc"] = ss["proc"]["drc"]
    ss.setdefault("rev", 0)  # muda quando o processo é substituído (novo, exemplo, carga)
    ss.setdefault("mensagem", None)
    ss.setdefault("etapa", "DFD")


def substituir_processo(proc: dict, mensagem: str | None = None):
    st.session_state["proc"] = proc
    st.session_state["drc"] = proc["drc"]
    st.session_state["rev"] += 1
    st.session_state["mensagem"] = mensagem
    st.session_state.pop("drc_conflitos", None)


def substituir_drc(drc: dict, mensagem: str | None = None):
    p = novo_processo()
    p["drc"] = drc
    substituir_processo(p, mensagem)


def k(*partes) -> str:
    return "w%d_" % st.session_state["rev"] + "_".join(str(p) for p in partes)


def campo_texto(secao: str, chave: str, rotulo: str, obrigatorio=False, area=False, ajuda=None, opcoes=None):
    drc = st.session_state["drc"]
    valor = drc[secao].get(chave, "")
    rotulo_ui = rotulo + (" *" if obrigatorio else "")
    chave_widget = k(secao, chave)
    if opcoes is not None:
        lista = list(opcoes)
        if valor not in lista:
            lista.append(valor)
        novo = st.selectbox(rotulo_ui, lista, index=lista.index(valor), key=chave_widget, help=ajuda)
    elif area:
        novo = st.text_area(rotulo_ui, value=valor, key=chave_widget, help=ajuda, height=110)
    else:
        novo = st.text_input(rotulo_ui, value=valor, key=chave_widget, help=ajuda)
    drc[secao][chave] = novo or ""


def _para_df(tabela: str, linhas: list[dict]) -> pd.DataFrame:
    colunas = [c for c, _ in TABELAS[tabela][1]]
    df = pd.DataFrame(linhas, columns=colunas) if linhas else pd.DataFrame(columns=colunas)
    return df.astype(object).where(df.notna(), "")


def _de_df(tabela: str, df: pd.DataFrame) -> list[dict]:
    colunas = [c for c, _ in TABELAS[tabela][1]]
    linhas = []
    for _, row in df.iterrows():
        linha = {}
        for c in colunas:
            v = row.get(c, "")
            if v is None or (isinstance(v, float) and pd.isna(v)):
                v = ""
            linha[c] = str(v).strip() if not isinstance(v, str) else v.strip()
        linhas.append(linha)
    return linhas


def tabela_editavel(tabela: str, ajuda: str | None = None):
    drc = st.session_state["drc"]
    _, colunas = TABELAS[tabela]
    rotulos = dict(colunas)
    if ajuda:
        st.caption(ajuda)
    config = {c: st.column_config.TextColumn(rotulo, width="medium") for c, rotulo in colunas}
    selecoes = {
        "prioridade": PRIORIDADES, "status": STATUS_REQUISITO, "probabilidade": NIVEIS,
        "impacto": IMPACTOS, "critica": SIM_NAO, "situacao": SITUACOES_PENDENCIA,
    }
    if tabela == "participantes":
        selecoes["papel"] = PAPEIS_PARTICIPANTE
    for c, opcoes in selecoes.items():
        if c in rotulos:
            config[c] = st.column_config.SelectboxColumn(rotulos[c], options=opcoes, width="small")
    if "id" in rotulos:
        config["id"] = st.column_config.TextColumn(rotulos["id"], width="small")
    for c in ("descricao", "criterio_aceitacao", "memoria", "justificativa", "tratamento",
              "pendencia", "resultado", "exigencia", "alternativa"):
        if c in rotulos:
            config[c] = st.column_config.TextColumn(rotulos[c], width="large")
    df = _para_df(tabela, drc.get(tabela, []))
    editado = st.data_editor(df, num_rows="dynamic", width="stretch", hide_index=True,
                             column_config=config, key=k("tab", tabela))
    drc[tabela] = _de_df(tabela, editado)


# ---------------------------------------------------------------------------
# Barra lateral: etapas e rascunho
# ---------------------------------------------------------------------------
def _situacao_etapas(proc):
    from app.processo import resultado_triagem, validar_ata, validar_dfd
    dfd_ok = not [x for x in validar_dfd(proc["dfd"]) if x["gravidade"] == "critico"]
    res = resultado_triagem(proc["triagem"])
    tri = "⬜" if res["pendentes"] else {"seguir": "✅", "seguir_reduzido": "✅", "ajustar": "⚠️", "outro": "⚠️"}[res["final"]]
    prog = progresso_entrevista(proc)
    ent = "✅" if prog["total"] and prog["feitas"] == prog["total"] else ("🟡" if prog["feitas"] else "⬜")
    ata = "✅" if any(proc["ata"].get(c) for c in ("problema", "resultado", "requisitos")) and \
        not [x for x in validar_ata(proc) if x["gravidade"] == "critico"] else "⬜"
    drc_ok = not criticos(validar(proc["drc"]))
    return {"DFD": "✅" if dfd_ok else "⬜", "Triagem": tri, "Entrevista": ent, "Ata": ata,
            "DRC": "✅" if drc_ok else "⬜"}


def barra_lateral(problemas):
    proc = st.session_state["proc"]
    drc = proc["drc"]
    with st.sidebar:
        st.markdown("### Etapas")
        sit = _situacao_etapas(proc)
        for i, etapa in enumerate(ETAPAS, 1):
            tipo = "primary" if etapa == st.session_state["etapa"] else "secondary"
            if st.button(f"{sit[etapa]} {i}. {rotulo_etapa(etapa)}", key="nav_" + etapa, width="stretch", type=tipo):
                st.session_state["etapa"] = etapa
                st.rerun()
        st.caption("✅ concluída/sem críticos · 🟡 em andamento · ⚠️ ajustar/outro · ⬜ pendente")

        st.divider()
        st.markdown("### Rascunho do processo")
        st.caption("O app **não guarda nada no servidor**. Baixe o JSON para salvar e carregue-o depois para continuar. "
                   "O arquivo reúne DFD, triagem, entrevista, ata e DRC. Rascunhos da Etapa 1 (só o DRC) também são aceitos.")
        st.download_button("⬇️ Baixar rascunho (.json)", data=processo_para_json(proc).encode("utf-8"),
                           file_name=nome_arquivo_processo(proc), mime="application/json",
                           width="stretch")
        arq = st.file_uploader("Carregar rascunho (.json)", type=["json"], key=k("upload"))
        if arq is not None and st.button("Carregar este rascunho", width="stretch"):
            try:
                novo, msg = processo_de_json(arq.getvalue())
            except RascunhoInvalido as exc:
                st.error(f"Não foi possível carregar: {exc}")
            else:
                substituir_processo(novo, msg + " Arquivo: " + arq.name)
                if novo.get("origem") == "migrado do esquema 1":
                    st.session_state["etapa"] = "DRC"
                st.rerun()

        st.divider()
        st.markdown("### Começar")
        c1, c2 = st.columns(2)
        if c1.button("Novo processo", width="stretch"):
            substituir_processo(novo_processo(), "Novo processo em branco. O conteúdo anterior foi descartado (baixe o JSON antes, se precisar).")
            st.session_state["etapa"] = "DFD"
            st.rerun()
        if c2.button("Exemplo", width="stretch", help="Carrega o exemplo fictício dos bebedouros, com DFD, entrevista, ata e DRC"):
            if EXEMPLO.exists():
                novo, _ = processo_de_json(EXEMPLO.read_bytes())
                substituir_processo(novo, "Exemplo fictício carregado.")
                st.rerun()
            else:
                st.warning("Arquivo de exemplo não encontrado.")

        st.divider()
        st.markdown("### Situação do DRC")
        nc, na = len(criticos(problemas)), len(avisos(problemas))
        if nc:
            st.error(str(nc) + " problema(s) crítico(s)")
        else:
            st.success("Sem problemas críticos")
        if na:
            st.warning(str(na) + " aviso(s)")
        st.caption("Hash do DRC: " + hash_conteudo(drc) + " · Hash do processo: " + hash_conteudo_processo(proc, 10))
        st.caption("Campos marcados com * são obrigatórios para a versão para assinatura.")


# ---------------------------------------------------------------------------
# Abas do DRC
# ---------------------------------------------------------------------------
def aba_identificacao():
    st.subheader("Identificação")
    c1, c2 = st.columns(2)
    with c1:
        campo_texto("identificacao", "nome", "Nome resumido da necessidade", True)
        campo_texto("identificacao", "unidade_demandante", "Unidade demandante", True)
        campo_texto("identificacao", "responsavel_demandante", "Responsável demandante (nome/cargo)", True)
        campo_texto("identificacao", "equipe_planejamento", "Equipe de planejamento (nomes e papéis)")
        campo_texto("identificacao", "dfd_pca", "DFD / item do PCA")
    with c2:
        campo_texto("identificacao", "tipo_contratacao", "Tipo de contratação", True, opcoes=TIPOS_CONTRATACAO)
        campo_texto("identificacao", "ata_elicitacao", "Ata de elicitação (data e referência)")
        campo_texto("identificacao", "versao_drc", "Versão do DRC", True, opcoes=list(VERSOES_DRC),
                    ajuda="Use 1.0 — validado somente depois da validação do demandante.")
        campo_texto("identificacao", "data", "Data (dd/mm/aaaa)", True)


def aba_problema():
    st.subheader("1. Problema e necessidade")
    st.caption("Descreva o problema sem mencionar a solução. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, I; IN 58/2022, art. 9º, I.")
    campo_texto("problema", "situacao_atual", "Situação atual", area=True)
    campo_texto("problema", "problema", "Problema", True, area=True)
    c1, c2 = st.columns(2)
    with c1:
        campo_texto("problema", "afetados", "Quem é afetado")
        campo_texto("problema", "frequencia", "Frequência/duração")
    with c2:
        campo_texto("problema", "impacto_nao_contratar", "Impacto de não contratar", True, area=True)
        campo_texto("problema", "contratacao_anterior", "Contratação anterior semelhante", area=True)


def aba_resultados():
    st.subheader("2. Resultado esperado e critérios de aceitação")
    st.caption("Como se saberá que a contratação deu certo. Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IX.")
    tabela_editavel("resultados", "Um resultado por linha (RES-01, RES-02...).")
    campo_texto("resultados_extra", "nivel_minimo", "Nível mínimo aceitável", area=True)


def aba_requisitos():
    st.subheader("3. Requisitos")
    st.caption("Requisitos necessários e suficientes à escolha da solução (IN 58/2022, art. 9º, II). "
               "Prioridade: essencial (sem ele não resolve), importante (degrada a solução) ou desejável (pode cair).")
    st.markdown("**3.1 Requisitos funcionais — o que a solução deve entregar/fazer**")
    tabela_editavel("requisitos_funcionais")
    st.markdown("**3.2 Requisitos não funcionais — como deve se comportar**")
    tabela_editavel("requisitos_nao_funcionais", "Qualidade, desempenho, garantia, assistência técnica, sustentabilidade, acessibilidade, sigilo, compatibilidade.")
    st.markdown("**3.3 Requisitos de conformidade — o que a norma exige**")
    tabela_editavel("requisitos_conformidade")
    st.markdown("**3.4 Exigências potencialmente restritivas**")
    tabela_editavel("restritivas", "Toda exigência que limita a competição precisa de justificativa ligada a requisito essencial (IN 58/2022, art. 9º, § 2º).")


def aba_quantitativos():
    st.subheader("4. Quantitativos e memória de cálculo")
    st.caption("Fundamento: Lei nº 14.133/2021, art. 18, § 1º, IV. Quantidade sem memória é pendência.")
    tabela_editavel("itens")
    campo_texto("quantitativos_extra", "variacao", "Variação ao longo do ano/entre unidades")
    campo_texto("quantitativos_extra", "entrega", "Entrega/execução (única ou parcelada, prazos)")
    campo_texto("quantitativos_extra", "correlatas", "Contratações correlatas/interdependentes")


def aba_alternativas():
    st.subheader("5. Alternativas consideradas")
    st.caption("Registram-se as alternativas conhecidas na elicitação para orientar o levantamento de mercado do ETP (Lei nº 14.133/2021, art. 18, § 1º, V).")
    tabela_editavel("alternativas")
    campo_texto("alternativas_extra", "parcelamento", "Parcelamento", area=True)


def aba_restricoes():
    st.subheader("6. Restrições")
    tabela_editavel("restricoes", "Orçamento, prazo limite, padronização/norma interna, sigilo etc.")


def aba_entrega():
    st.subheader("7. Condições de entrega e execução")
    st.caption("Alimenta o modelo de execução do TR (IN 81/2022, art. 9º, V).")
    campo_texto("entrega", "local_prazo", "Local e prazo", area=True)
    campo_texto("entrega", "recebimento", "Recebimento", area=True)
    campo_texto("entrega", "instalacao", "Instalação/configuração/treinamento")
    campo_texto("entrega", "restricoes_local", "Restrições do local")


def aba_riscos():
    st.subheader("8. Riscos e providências prévias")
    st.caption("Fundamento: Lei nº 14.133/2021, art. 18, X, e art. 169. O mapa de riscos formal é atualizado ao final do ETP e do TR.")
    tabela_editavel("riscos")
    campo_texto("riscos_extra", "providencias", "Providências antes do contrato", area=True)
    campo_texto("riscos_extra", "impactos_ambientais", "Impactos ambientais e mitigação", area=True)


def aba_gestao():
    st.subheader("9. Gestão, fiscalização e pagamento")
    st.caption("Modelo de gestão e critérios de medição e pagamento (Lei nº 14.133/2021, art. 6º, XXIII, f e g); fiscalização pelo art. 117.")
    campo_texto("gestao", "fiscal_gestor", "Fiscal/gestor indicado")
    campo_texto("gestao", "como_fiscalizar", "Como fiscalizar cada critério de aceitação", area=True)
    campo_texto("gestao", "medicao_pagamento", "Medição e pagamento", area=True)
    campo_texto("gestao", "ocorrencias", "Ocorrências com glosa/sanção", area=True)


def aba_matriz():
    st.subheader("10. Matriz de rastreabilidade")
    st.caption("Necessidade → requisito → ETP → TR → edital/contrato → fiscalização. Requisito sem necessidade é candidato a remoção; requisito essencial sem fiscalização é promessa sem verificação.")
    tabela_editavel("rastreabilidade")


def aba_pendencias():
    st.subheader("11. Pendências")
    st.caption("Informação desconhecida vira pendência — nunca é inventada. Pendência crítica aberta impede a validação do DRC.")
    tabela_editavel("pendencias")


def aba_validacao():
    st.subheader("12. Validação e histórico de versões")
    st.info("**Validação do demandante:** confirmo que o problema, o resultado esperado e os requisitos essenciais descritos neste DRC correspondem à necessidade da unidade.")
    st.markdown("**Participantes e assinaturas**")
    tabela_editavel("participantes", "Cada participante com nome aparece no quadro de assinaturas do PDF.")
    campo_texto("validacao", "declaracao_demandante", "Registro da validação do demandante (ex.: validado em reunião de ...)", area=True)
    st.markdown("**Histórico de versões**")
    tabela_editavel("historico")


def _lista_problemas(lista, icone):
    for p in lista:
        st.markdown(icone + " **" + p["secao"] + "** — " + p["mensagem"] + "  \n"
                    "<span style='color:#555;font-size:0.9em'>Motivo: " + p["motivo"] + "</span>",
                    unsafe_allow_html=True)


def aba_exportar(problemas):
    drc = st.session_state["drc"]
    st.subheader("Validação e exportação")
    crit, avs = criticos(problemas), avisos(problemas)
    c1, c2, c3 = st.columns(3)
    c1.metric("Problemas críticos", len(crit))
    c2.metric("Avisos", len(avs))
    c3.metric("Hash do conteúdo", hash_conteudo(drc))

    if crit and BLOQUEAR_PDF_COM_CRITICOS:
        st.error("A **versão para assinatura** está bloqueada enquanto houver problema crítico. O PDF de rascunho continua disponível.")
    elif crit:
        st.warning("⚠️ **Atenção:** há " + str(len(crit)) + " problema(s) crítico(s) de validação. A versão para assinatura "
                   "pode ser gerada mesmo assim, mas sairá com a seção **\"Pendências na data da emissão\"**, listando esses problemas.")
    if crit:
        with st.expander("O que falta e por quê (" + str(len(crit)) + " crítico(s))", expanded=True):
            _lista_problemas(crit, "❌")
    else:
        st.success("Nenhum problema crítico: a versão para assinatura pode ser gerada.")
    if avs:
        with st.expander("Avisos (" + str(len(avs)) + ") — não bloqueiam a assinatura"):
            _lista_problemas(avs, "⚠️")

    st.divider()
    col1, col2, col3 = st.columns(3)
    try:
        rascunho = gerar_pdf(drc, MODO_RASCUNHO)
        col1.download_button("📄 PDF RASCUNHO (marca d'água)", data=rascunho,
                             file_name=nome_arquivo(drc, "-rascunho.pdf"), mime="application/pdf",
                             width="stretch")
    except Exception as exc:  # pragma: no cover
        col1.error("Erro ao gerar o PDF de rascunho: " + str(exc))

    if crit and BLOQUEAR_PDF_COM_CRITICOS:
        col2.button("✍️ PDF versão para assinatura", disabled=True, width="stretch",
                    help="Bloqueado: resolva os problemas críticos.")
    else:
        if crit:
            col2.warning("Será emitida com " + str(len(crit)) + " pendência(s) crítica(s) listada(s) no próprio PDF.")
        try:
            assinatura = gerar_pdf(drc, MODO_ASSINATURA)
            col2.download_button("✍️ PDF versão para assinatura", data=assinatura,
                                 file_name=nome_arquivo(drc, "-para-assinatura.pdf"),
                                 mime="application/pdf", width="stretch", type="primary")
        except AssinaturaBloqueada:
            col2.button("✍️ PDF versão para assinatura", disabled=True, width="stretch")

    col3.download_button("⬇️ Só o DRC (.json, formato da Etapa 1)", data=__import__("app.rascunho", fromlist=["para_json"]).para_json(drc).encode("utf-8"),
                         file_name=nome_arquivo(drc, ".json"), mime="application/json",
                         width="stretch")
    st.caption("O PDF traz o cabeçalho do IFMA, a versão do DRC, a data, o hash do conteúdo e o quadro de assinaturas. "
               "Depois de assinado, guarde o JSON do processo junto, para poder retomar ou revisar.")


def pagina_drc():
    st.subheader("5. Documento de Requisitos da Contratação (DRC)")
    painel_gerar_drc()
    nomes = ["Identificação", "1. Problema", "2. Resultados", "3. Requisitos", "4. Quantitativos",
             "5. Alternativas", "6. Restrições", "7. Entrega", "8. Riscos", "9. Gestão",
             "10. Matriz", "11. Pendências", "12. Validação", "✅ Validação e PDF"]
    abas = st.tabs(nomes)
    funcoes = [aba_identificacao, aba_problema, aba_resultados, aba_requisitos, aba_quantitativos,
               aba_alternativas, aba_restricoes, aba_entrega, aba_riscos, aba_gestao, aba_matriz,
               aba_pendencias, aba_validacao]
    for aba, func in zip(abas, funcoes):
        with aba:
            func()
    problemas = validar(st.session_state["drc"])
    with abas[-1]:
        aba_exportar(problemas)
    navegacao_rodape("DRC")


# ---------------------------------------------------------------------------
def main():
    _iniciar()
    destino = st.session_state.pop("etapa_destino", None)
    if destino:
        st.session_state["etapa"] = destino
    etapa = st.session_state["etapa"]
    problemas = validar(st.session_state["drc"])
    barra_lateral(problemas)

    st.markdown(
        "<div style='background:" + VERDE + ";color:white;padding:12px 18px;border-radius:6px;"
        "border-bottom:4px solid #CD191E'>"
        "<div style='font-size:0.85em'>Instituto Federal do Maranhão — IFMA · Engenharia de Artefatos de Contratação (piloto)</div>"
        "<div style='font-size:1.5em;font-weight:700'>Artefatos da contratação: Importar DFD → Triagem → Entrevista → Ata → DRC</div></div>",
        unsafe_allow_html=True)
    st.caption("Etapa 2 — importação do DFD do Compras.gov.br, triagem, entrevista guiada, ata de elicitação e DRC, com exportação em PDF para assinatura da ata e do DRC. "
               "O DFD é elaborado pelo requisitante no Compras.gov.br e importado aqui; a ata e o DRC apoiam a elicitação e a preparação do ETP e do TR, "
               "que continuam sendo elaborados nos sistemas oficiais.")
    st.markdown("  →  ".join(("**[" + rotulo_etapa(e) + "]**" if e == etapa else rotulo_etapa(e)) for e in ETAPAS))

    if st.session_state.get("mensagem"):
        st.info(st.session_state.pop("mensagem"))

    if etapa == "DFD":
        pagina_dfd()
    elif etapa == "Triagem":
        pagina_triagem()
    elif etapa == "Entrevista":
        pagina_entrevista()
    elif etapa == "Ata":
        pagina_ata()
    else:
        pagina_drc()


main()
