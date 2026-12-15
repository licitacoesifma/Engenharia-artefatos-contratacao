"""Telas da Etapa 2: DFD, triagem, entrevista guiada e ata de elicitação."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from .mapeamento import MAPEAMENTO, aplicar_drc, planejar_drc
from .pdf_drc import MODO_ASSINATURA, MODO_RASCUNHO
from .importar_dfd import DFDImportacaoErro, aplicar_importacao, extrair_dfd_comprasgov, pdf_original
from .pdf_documentos import gerar_pdf_ata
from .processo import normalizar_dfd
from .processo import (
    CAMPOS_DFD, COLUNAS_ITENS_DFD, COLUNAS_PARTICIPANTES, COLUNAS_RESPONSAVEIS_DFD, ETAPAS, rotulo_etapa,
    IDENTIFICACAO_DFD, PRIORIDADES_DFD, ROTEIRO, SECOES_ATA, TIPOS_ITEM_DFD,
    gerar_ata, nome_arquivo_doc, pendencias_entrevista, progresso_entrevista, resposta,
    resultado_triagem, status_pergunta, validar_ata, validar_dfd,
)

ICONES = {"respondida": "✅", "pendencia": "❓", "pulada": "⏭️", "sem_resposta": "⬜"}


ROTULO_ORIGEM = {"norma": "Norma", "técnica": "Técnica", "prática": "Prática"}


def proc() -> dict:
    return st.session_state["proc"]


def k(*partes) -> str:
    return "p%d_" % st.session_state["rev"] + "_".join(str(p) for p in partes)


def ir_para(etapa: str):
    st.session_state["etapa_destino"] = etapa


def _df(linhas, colunas):
    chaves = [c for c, _ in colunas]
    df = pd.DataFrame(linhas, columns=chaves) if linhas else pd.DataFrame(columns=chaves)
    return df.astype(object).where(df.notna(), "")


def _linhas(df, colunas):
    chaves = [c for c, _ in colunas]
    saida = []
    for _, row in df.iterrows():
        linha = {}
        for c in chaves:
            v = row.get(c, "")
            if v is None or (isinstance(v, float) and pd.isna(v)):
                v = ""
            linha[c] = str(v).strip()
        saida.append(linha)
    return saida


def tabela_generica(dono: dict, chave: str, colunas, nome: str, selecoes: dict | None = None, ajuda: str | None = None):
    if ajuda:
        st.caption(ajuda)
    config = {c: st.column_config.TextColumn(r, width="medium") for c, r in colunas}
    for c, ops in (selecoes or {}).items():
        config[c] = st.column_config.SelectboxColumn(dict(colunas)[c], options=ops, width="small")
    editado = st.data_editor(_df(dono.get(chave, []), colunas), num_rows="dynamic", width="stretch",
                             hide_index=True, column_config=config, key=k(nome))
    dono[chave] = _linhas(editado, colunas)


def campo(dono: dict, chave: str, rotulo: str, area=False, opcoes=None, obrigatorio=False, ajuda=None, nome=None):
    rotulo_ui = rotulo + (" *" if obrigatorio else "")
    valor = dono.get(chave, "")
    kw = k(nome or chave)
    if opcoes is not None:
        lista = list(opcoes)
        if valor not in lista:
            lista.append(valor)
        novo = st.selectbox(rotulo_ui, lista, index=lista.index(valor), key=kw, help=ajuda)
    elif area:
        novo = st.text_area(rotulo_ui, value=valor, key=kw, help=ajuda, height=110)
    else:
        novo = st.text_input(rotulo_ui, value=valor, key=kw, help=ajuda)
    dono[chave] = novo or ""


def navegacao_rodape(atual: str):
    i = ETAPAS.index(atual)
    st.divider()
    c1, _, c3 = st.columns([1, 2, 1])
    if i > 0 and c1.button("← " + rotulo_etapa(ETAPAS[i - 1]), key=k("ant", atual), width="stretch"):
        ir_para(ETAPAS[i - 1])
        st.rerun()
    if i < len(ETAPAS) - 1 and c3.button(rotulo_etapa(ETAPAS[i + 1]) + " →", key=k("prox", atual), width="stretch", type="primary"):
        ir_para(ETAPAS[i + 1])
        st.rerun()


def botoes_pdf(gerador, p, prefixo, problemas, nome_doc):
    crit = [x for x in problemas if x["gravidade"] == "critico"]
    if crit:
        st.warning("⚠️ **Atenção:** há " + str(len(crit)) + " problema(s) crítico(s) de validação. A versão para assinatura "
                   "pode ser gerada mesmo assim, mas sairá com a seção **\"Pendências na data da emissão\"**.")
    c1, c2 = st.columns(2)
    c1.download_button("📄 PDF RASCUNHO (marca d'água)", data=gerador(p, MODO_RASCUNHO),
                       file_name=nome_arquivo_doc(p, prefixo, "-rascunho.pdf"), mime="application/pdf",
                       width="stretch", key=k("pdf", prefixo, "r"))
    c2.download_button("✍️ PDF versão para assinatura", data=gerador(p, MODO_ASSINATURA),
                       file_name=nome_arquivo_doc(p, prefixo, "-para-assinatura.pdf"), mime="application/pdf",
                       width="stretch", type="primary", key=k("pdf", prefixo, "a"))


def lista_problemas(problemas):
    for x in problemas:
        icone = "❌" if x["gravidade"] == "critico" else "⚠️"
        st.markdown(icone + " **" + x["secao"] + "** — " + x["mensagem"] + "  \n"
                    "<span style='color:#555;font-size:0.9em'>Motivo: " + x["motivo"] + "</span>",
                    unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Importar DFD (Compras.gov.br)
# ---------------------------------------------------------------------------
def _aplicar_pdf(p, dados: bytes, nome: str):
    try:
        extraido = extrair_dfd_comprasgov(dados)
    except DFDImportacaoErro as exc:
        st.session_state["dfd_erro_importacao"] = str(exc)
        return
    except Exception as exc:  # arquivo corrompido ou inesperado
        st.session_state["dfd_erro_importacao"] = "Não foi possível ler o PDF: " + str(exc)
        return
    p["dfd"] = normalizar_dfd(aplicar_importacao(p["dfd"], extraido, dados, nome))
    st.session_state.pop("dfd_erro_importacao", None)
    st.session_state["rev"] += 1
    n = len(extraido["nao_encontrados"])
    st.session_state["mensagem"] = ("DFD importado de " + nome + ". Confira os campos abaixo e corrija o que for preciso."
                                    + (f" Não encontrados: {n}." if n else ""))


def pagina_dfd():
    p = proc()
    dfd = p["dfd"]
    st.subheader("1. Importar DFD (Compras.gov.br)")
    st.caption("O requisitante elabora o DFD no Compras.gov.br. Envie aqui o PDF do DFD exportado do Compras.gov.br "
               "(opção de visualizar o DFD completo e baixar em PDF) para preencher os dados do processo. "
               "O app não gera outro DFD. Confira os campos extraídos e corrija o que for preciso; "
               "se a extração falhar, preencha manualmente. Conteúdo previsto no art. 8º do Decreto nº 10.947/2022.")

    imp = dfd.get("importacao") or {}
    with st.container(border=True):
        arq = st.file_uploader("PDF do DFD exportado do Compras.gov.br", type=["pdf"], key=k("dfd_upload"))
        c1, c2 = st.columns([1, 2])
        if c1.button("Importar DFD", type="primary", width="stretch", disabled=arq is None, key=k("dfd_importar")):
            _aplicar_pdf(p, arq.getvalue(), arq.name)
            st.rerun()
        if st.session_state.get("dfd_erro_importacao"):
            st.error(st.session_state["dfd_erro_importacao"] + " Você pode preencher os campos manualmente abaixo.")
        if imp.get("arquivo_nome"):
            c2.success(f"Arquivo importado: **{imp['arquivo_nome']}** em {imp.get('importado_em', '')}"
                       + (f" · DFD nº {imp.get('numero_dfd')}" if imp.get("numero_dfd") else "")
                       + (f" · {imp.get('paginas_ignoradas')} página(s) de autenticação do SUAP ignorada(s)"
                          if imp.get("paginas_ignoradas") else ""))
            original = pdf_original(dfd)
            if original:
                c2.download_button("⬇️ Baixar o PDF original importado", data=original,
                                   file_name=imp["arquivo_nome"], mime="application/pdf", key=k("dfd_original"))
            if imp.get("nao_encontrados"):
                st.warning("Não encontrados no PDF (preencha manualmente se constarem no DFD): "
                           + ", ".join(imp["nao_encontrados"]) + ".")
            else:
                st.caption("Todos os campos principais foram encontrados no PDF. Confira mesmo assim.")
        else:
            c2.caption("Nenhum PDF importado ainda. Os campos abaixo podem ser preenchidos manualmente.")

    st.markdown("#### Conferência dos dados do DFD")
    nao = set(imp.get("nao_encontrados") or [])

    def marca(rotulo_busca, rotulo):
        return rotulo + (" ⚠️ não encontrado no PDF" if rotulo_busca in nao else "")

    st.markdown("**Identificação**")
    cols = st.columns(5)
    for col, (c, rotulo) in zip(cols, IDENTIFICACAO_DFD):
        with col:
            busca = {"numero": "Número do DFD", "uasg": "UASG"}.get(c, "")
            campo(dfd, c, marca(busca, rotulo), nome="dfd_" + c)
    c1, c2 = st.columns(2)
    with c1:
        campo(dfd, "area_requisitante", marca("Área requisitante", "Área requisitante"), nome="dfd_area_req")
        campo(dfd, "demandante", "Demandante (Despacho: Demandante do Serviço/Material)", nome="dfd_demandante")
    with c2:
        campo(dfd, "editado_por", "Editado por", nome="dfd_editado")
        campo(dfd, "responsavel_lancamento", "Responsável pelo lançamento do DFD", nome="dfd_lanc")
    st.markdown("**Informações do DFD**")
    buscas = {"justificativa": "Justificativa de necessidade", "descricao_objeto": "Descrição sucinta do objeto",
              "data_conclusao": "Data da conclusão da contratação"}
    for c, inciso, rotulo, obrig in CAMPOS_DFD:
        r = marca(buscas.get(c, ""), inciso + " — " + rotulo)
        if c == "prioridade":
            campo(dfd, c, r, opcoes=PRIORIDADES_DFD, obrigatorio=obrig and not imp.get("arquivo_nome"), nome="dfd_" + c,
                  ajuda="O PDF exportado do Compras.gov.br pode não trazer o grau de prioridade; informe se souber.")
        elif c in ("justificativa",):
            campo(dfd, c, r, area=True, obrigatorio=obrig, nome="dfd_" + c)
        else:
            campo(dfd, c, r, obrigatorio=obrig, nome="dfd_" + c,
                  ajuda="Formato dd/mm/aaaa" if c == "data_conclusao" else
                  ("Até 200 caracteres no Compras.gov.br" if c == "descricao_objeto" else None))
    campo(dfd, "justificativa_prioridade", "Justificativa da prioridade", area=True, nome="dfd_just_prio")
    campo(dfd, "acompanhamento", "Acompanhamento", area=True, nome="dfd_acomp")
    st.markdown("**Materiais e serviços (CATMAT/CATSER)**" + (" ⚠️ não encontrado no PDF" if "Materiais/Serviços (itens)" in nao else ""))
    tabela_generica(dfd, "itens", COLUNAS_ITENS_DFD, "dfd_itens", {"tipo": TIPOS_ITEM_DFD},
                    "Se houver itens, eles alimentam a tabela de quantitativos do DRC. Quando o PDF traz só o grupo, a descrição recebe o grupo.")
    st.markdown("**Responsáveis**" + (" ⚠️ não encontrado no PDF" if "Responsáveis" in nao else ""))
    tabela_generica(dfd, "responsaveis", COLUNAS_RESPONSAVEIS_DFD, "dfd_resp")
    with st.expander("Equipe requisitante (participantes da ata e do processo)"):
        tabela_generica(dfd, "participantes", COLUNAS_PARTICIPANTES, "dfd_part")

    st.divider()
    problemas = validar_dfd(dfd)
    crit = [x for x in problemas if x["gravidade"] == "critico"]
    st.markdown("**Conferência automática** — " + str(len(crit)) + " campo(s) obrigatório(s) faltando, "
                + str(len(problemas) - len(crit)) + " aviso(s)")
    if problemas:
        with st.expander("O que falta e por quê", expanded=bool(crit)):
            lista_problemas(problemas)
    else:
        st.success("Dados do DFD completos.")
    navegacao_rodape("DFD")


# ---------------------------------------------------------------------------
# Triagem
# ---------------------------------------------------------------------------
def pagina_triagem():
    p = proc()
    t = p["triagem"]
    st.subheader("2. Triagem rápida (antes da entrevista)")
    st.caption("Preencher com o DFD em mãos; se algo falhar, resolver antes de elicitar (roteiro, seção 2).")
    for q in ROTEIRO["triagem"]:
        st.markdown("**" + q["id"] + ". " + q["pergunta"] + "**")
        st.caption("Fonte: " + q["fonte"])
        if q.get("origem"):
            st.caption("Origem (" + ROTULO_ORIGEM.get(q.get("tipo_origem", ""), q.get("tipo_origem", "")) + "): " + q["origem"])
        c1, c2 = st.columns([1, 1])
        with c1:
            campo(t[q["id"]], "resposta", "Resposta", opcoes=[""] + q["opcoes"], nome="tri_" + q["id"])
        with c2:
            campo(t[q["id"]], "observacao", "Observação / justificativa", nome="tri_obs_" + q["id"])
    res = resultado_triagem(t)
    st.divider()
    st.markdown("**Resultado da triagem**")
    sugerido = res["descricao"]
    if res["sugerido"] == "seguir":
        st.success("Sugestão: " + sugerido)
    elif res["sugerido"] == "seguir_reduzido":
        st.info("Sugestão: " + sugerido)
    else:
        st.warning("Sugestão: " + sugerido)
    for m in res["motivos"]:
        st.markdown("- " + m)
    opcoes = [""] + list(ROTEIRO["resultados_triagem"].keys())
    rotulos = {"": "(usar a sugestão)", **ROTEIRO["resultados_triagem"]}
    atual = t.get("resultado_manual", "")
    escolha = st.selectbox("Encaminhamento decidido pela equipe", opcoes,
                           index=opcoes.index(atual) if atual in opcoes else 0,
                           format_func=lambda x: rotulos[x], key=k("tri_manual"))
    t["resultado_manual"] = escolha
    campo(t, "justificativa", "Justificativa do encaminhamento", area=True, nome="tri_just")
    st.caption("Resultado final: " + ROTEIRO["resultados_triagem"][resultado_triagem(t)["final"]])

    with st.expander("Sinais de alerta durante a entrevista (roteiro, seção 4)"):
        sinais_df = pd.DataFrame(ROTEIRO["sinais_alerta"])
        if "tipo_origem" in sinais_df:
            sinais_df["tipo_origem"] = sinais_df["tipo_origem"].map(lambda t: ROTULO_ORIGEM.get(t, t))
        st.table(sinais_df.rename(
            columns={"sinal": "Sinal", "risco": "Risco", "reacao": "Reação",
                     "origem": "Origem", "tipo_origem": "Tipo de origem"}).drop(columns=["id"], errors="ignore"))
    navegacao_rodape("Triagem")


# ---------------------------------------------------------------------------
# Entrevista guiada
# ---------------------------------------------------------------------------
def _salvar_resposta(e, pid, texto, nao_sei, obs, pulada, motivo):
    e["respostas"][pid] = {"resposta": (texto or "").strip(), "nao_sei": bool(nao_sei),
                           "observacao": (obs or "").strip(), "pulada": bool(pulada),
                           "motivo_pulo": (motivo or "").strip()}


def pagina_entrevista():
    p = proc()
    e = p["entrevista"]
    st.subheader("3. Entrevista guiada com o demandante")
    st.caption("Uma pergunta por vez (roteiro, seção 1). Resposta que o demandante não sabe vira pendência — nunca é inventada.")
    c1, c2, c3 = st.columns(3)
    with c1:
        campo(e, "data", "Data da entrevista (dd/mm/aaaa)", nome="ent_data")
    with c2:
        campo(e, "entrevistador", "Entrevistador", nome="ent_entrevistador")
    with c3:
        campo(e, "demandante", "Demandante entrevistado", nome="ent_demandante")

    prog = progresso_entrevista(p)
    perguntas = prog["perguntas"]
    if prog["tipo"] == "":
        st.caption("Dica: responda a triagem (T2) para incluir as perguntas adicionais de bem comum ou de serviço comum.")
    if resultado_triagem(p["triagem"])["final"] == "seguir_reduzido":
        st.info("Roteiro reduzido pela triagem: blocos B, C, E e fechamento.")
    st.progress(prog["feitas"] / prog["total"] if prog["total"] else 0,
                text=f"Progresso: {prog['feitas']} de {prog['total']} perguntas tratadas "
                     f"({prog['respondida']} respondidas, {prog['pendencia']} pendências, {prog['pulada']} puladas)")

    with st.expander("Visão geral das perguntas"):
        linhas = []
        for i, q in enumerate(perguntas):
            stt = status_pergunta(e, q["id"])
            linhas.append({"#": i + 1, "Pergunta": q["id"], "Bloco": q["bloco"], "Situação": ICONES[stt] + " " + stt.replace("_", " ")})
        st.dataframe(pd.DataFrame(linhas), hide_index=True, width="stretch")
        destino = st.selectbox("Ir para a pergunta", list(range(len(perguntas))),
                               format_func=lambda i: perguntas[i]["id"] + " — " + perguntas[i]["pergunta"][:80],
                               key=k("ent_ir"))
        if st.button("Ir", key=k("ent_ir_btn")):
            e["posicao"] = destino
            st.rerun()

    pos = min(e.get("posicao", 0), len(perguntas))
    if pos >= len(perguntas):
        _fechamento(p, prog)
        navegacao_rodape("Entrevista")
        return

    q = perguntas[pos]
    st.markdown(f"#### Bloco {q['bloco']} — {q['bloco_titulo']}")
    bloco = next(b for b in ROTEIRO["blocos"] if b["bloco"] == q["bloco"])
    if bloco.get("objetivo"):
        st.caption(bloco["objetivo"])
    st.markdown(f"### {q['id']}. {q['pergunta']}")
    if q.get("aprofundar_se"):
        st.info("Aprofundar se… " + q["aprofundar_se"])
    st.caption("Alimenta: " + q.get("alimenta", "—"))
    if q.get("origem"):
        with st.expander("Origem desta pergunta"):
            st.caption(ROTULO_ORIGEM.get(q.get("tipo_origem", ""), q.get("tipo_origem", "")) + " — " + q["origem"])

    # pré-preenchimento a partir do DFD
    dfd = p["dfd"]
    dicas = {"A1": dfd.get("area_responsavel", ""), "E1": dfd.get("quantidade", ""),
             "H1": dfd.get("estimativa_valor", ""), "G5": "", "A2": dfd.get("ano_pca", "")}
    r = resposta(e, q["id"])
    if dicas.get(q["id"]) and not r["resposta"]:
        st.caption("No DFD consta: " + dicas[q["id"]] + " — confirme com o demandante se continua válido.")

    kk = k("ent", q["id"], pos)
    texto = st.text_area("Resposta (registre o que foi dito, não a interpretação)", value=r["resposta"],
                         key=kk + "_resp", height=120, disabled=False)
    c1, c2 = st.columns(2)
    nao_sei = c1.checkbox("Não sei / pendência", value=r["nao_sei"], key=kk + "_ns",
                          help="Gera uma pendência, que vai para a ata e para o DRC.")
    pulada = c2.checkbox("Pular esta pergunta", value=r["pulada"], key=kk + "_pul")
    motivo = ""
    if pulada:
        motivo = st.text_input("Motivo do salto", value=r["motivo_pulo"], key=kk + "_mot")
    obs = st.text_input("Observações do entrevistador", value=r["observacao"], key=kk + "_obs")

    sinais_bloco = [s["sinal"] for s in ROTEIRO["sinais_alerta"]]
    with st.expander("Registrar sinal de alerta nesta pergunta"):
        s_sel = st.selectbox("Sinal", [""] + sinais_bloco, key=kk + "_sinal")
        s_obs = st.text_input("Observação sobre o sinal", key=kk + "_sinal_obs")
        if s_sel:
            rea = next(s for s in ROTEIRO["sinais_alerta"] if s["sinal"] == s_sel)
            st.caption("Risco: " + rea["risco"] + " · Reação: " + rea["reacao"])
        if st.button("Registrar sinal", key=kk + "_sinal_btn") and s_sel:
            e["sinais"].append({"sinal": s_sel, "pergunta": q["id"], "observacao": s_obs.strip()})
            st.rerun()
    sinais_aqui = [s for s in e["sinais"] if s["pergunta"] == q["id"]]
    for s in sinais_aqui:
        st.markdown("⚠️ " + s["sinal"] + (": " + s["observacao"] if s["observacao"] else ""))

    def gravar():
        _salvar_resposta(e, q["id"], texto, nao_sei, obs, pulada, motivo)

    b1, b2, b3 = st.columns([1, 1, 1])
    if b1.button("← Anterior", key=kk + "_ant", disabled=pos == 0, width="stretch"):
        gravar()
        e["posicao"] = pos - 1
        st.rerun()
    if b2.button("Salvar", key=kk + "_salvar", width="stretch"):
        gravar()
        st.rerun()
    ultimo = pos == len(perguntas) - 1
    if b3.button("Concluir perguntas →" if ultimo else "Próxima →", key=kk + "_prox", width="stretch", type="primary"):
        gravar()
        e["posicao"] = pos + 1
        st.rerun()
    navegacao_rodape("Entrevista")


def _fechamento(p, prog):
    e = p["entrevista"]
    bloco_k = next(b for b in ROTEIRO["blocos"] if b["bloco"] == "K")
    st.markdown("#### Bloco K — Fechamento e validação")
    for i, item in enumerate(bloco_k["fechamento"], 1):
        if isinstance(item, dict):
            st.markdown(f"{i}. {item['texto']}")
            if item.get("origem"):
                st.caption("Origem (" + ROTULO_ORIGEM.get(item.get("tipo_origem", ""), "") + "): " + item["origem"])
        else:
            st.markdown(f"{i}. {item}")
    st.markdown("**Playback — leia de volta ao demandante:**")
    partes = [("Problema (B)", ["B1", "B4", "B5"]), ("Resultado esperado (C)", ["C1", "C2", "C3"]),
              ("Requisitos (D)", ["D1", "D2", "D3", "D4", "D5", "D6"]),
              ("Quantitativo e memória (E)", ["E1", "E2"]), ("Restrições (H)", ["H1", "H2", "H3", "H4"])]
    for titulo, ids in partes:
        textos = [f"{pid}: {resposta(e, pid)['resposta']}" for pid in ids if resposta(e, pid)["resposta"] and not resposta(e, pid)["nao_sei"]]
        st.markdown("*" + titulo + "*  \n" + ("  \n".join(textos) if textos else "— sem respostas registradas —"))
    pend = pendencias_entrevista(p)
    st.markdown("**Pendências da entrevista (" + str(len(pend)) + ")**")
    if pend:
        st.dataframe(pd.DataFrame([{"#": x["id"], "Pendência": x["pendencia"]} for x in pend]),
                     hide_index=True, width="stretch")
    else:
        st.success("Nenhuma pendência.")
    if e["sinais"]:
        st.markdown("**Sinais de alerta registrados**")
        for s in e["sinais"]:
            st.markdown("- " + s["sinal"] + (f" (pergunta {s['pergunta']})" if s["pergunta"] else ""))
    c1, c2 = st.columns(2)
    if c1.button("← Voltar à última pergunta", key=k("ent_volta"), width="stretch"):
        e["posicao"] = max(0, len(prog["perguntas"]) - 1)
        st.rerun()
    if c2.button("Gerar ata a partir da entrevista →", key=k("ent_ata"), width="stretch", type="primary"):
        p["ata"] = gerar_ata(p)
        st.session_state["rev"] += 1
        st.session_state["mensagem"] = "Ata gerada a partir das respostas da entrevista. Revise antes de exportar."
        ir_para("Ata")
        st.rerun()


# ---------------------------------------------------------------------------
# Ata
# ---------------------------------------------------------------------------
def pagina_ata():
    p = proc()
    ata = p["ata"]
    st.subheader("4. Ata de elicitação")
    st.caption("Modelo da seção 5.1 do roteiro. A ata guarda o que foi dito; a interpretação vira requisito no DRC.")
    if st.button("Gerar/atualizar ata a partir da entrevista", key=k("ata_gerar")):
        p["ata"] = gerar_ata(p)
        st.session_state["rev"] += 1
        st.session_state["mensagem"] = "Ata atualizada a partir da entrevista."
        st.rerun()
    cols = st.columns(3)
    for col, (c, r) in zip(cols * 2, [("objeto", "Objeto/necessidade resumida"), ("data", "Data"),
                                      ("demandante", "Demandante"), ("unidade", "Unidade"),
                                      ("entrevistador", "Entrevistador"), ("dfd_pca", "DFD/PCA")]):
        with col:
            campo(ata, c, r, nome="ata_" + c)
    for c, r in SECOES_ATA:
        campo(ata, c, r, area=True, nome="ata_" + c)
    campo(ata, "sinais", "Sinais de alerta observados", area=True, nome="ata_sinais")
    campo(ata, "pendencias", "Pendências", area=True, nome="ata_pend")
    campo(ata, "validacao", "Validação do demandante (registro)", area=True, nome="ata_val")
    st.markdown("**Equipe requisitante / assinaturas da ata**")
    tabela_generica(ata, "participantes", COLUNAS_PARTICIPANTES, "ata_part")

    st.divider()
    problemas = validar_ata(p)
    crit = [x for x in problemas if x["gravidade"] == "critico"]
    st.markdown("**Validação da ata** — " + str(len(crit)) + " crítico(s), " + str(len(problemas) - len(crit)) + " aviso(s)")
    if problemas:
        with st.expander("O que falta e por quê", expanded=bool(crit)):
            lista_problemas(problemas)
    botoes_pdf(gerar_pdf_ata, p, "ata", problemas, "Ata")
    navegacao_rodape("Ata")


# ---------------------------------------------------------------------------
# DRC: geração a partir da entrevista
# ---------------------------------------------------------------------------
def painel_gerar_drc():
    p = proc()
    with st.expander("Gerar/atualizar DRC a partir da entrevista, do DFD e da ata", expanded=False):
        st.caption("O mapeamento está em app/dados/mapeamento_drc.json. O que você já editou no DRC não é sobrescrito sem confirmação. "
                   "As pendências da entrevista vão para a seção 11 do DRC.")
        pend = pendencias_entrevista(p)
        st.caption(f"Pendências da entrevista hoje: {len(pend)}.")
        if st.button("Gerar/atualizar DRC a partir da entrevista", key=k("drc_gerar"), type="primary"):
            plano = planejar_drc(p)
            if plano["conflitos"]:
                st.session_state["drc_conflitos"] = plano["conflitos"]
            else:
                novo, rel = aplicar_drc(p)
                st.session_state["proc"] = novo
                st.session_state["drc"] = novo["drc"]
                st.session_state["rev"] += 1
                st.session_state["mensagem"] = ("DRC atualizado: " + str(len(rel["alteracoes"])) + " seção(ões)/campo(s) alterado(s)."
                                                if rel["alteracoes"] else "DRC já estava atualizado; nada mudou.")
                st.rerun()
        conflitos = st.session_state.get("drc_conflitos")
        if conflitos:
            st.warning("Há conteúdo do DRC editado por você que seria substituído:")
            for c in conflitos:
                st.markdown("- **" + c["rotulo"] + "** — atual: " + str(c["atual"])[:200])
            c1, c2, c3 = st.columns(3)
            if c1.button("Manter minhas edições", key=k("drc_manter"), width="stretch"):
                novo, rel = aplicar_drc(p, sobrescrever=False)
                # aplica só o que não conflita
                novo, rel = _aplicar_sem_conflitos(p)
                st.session_state["proc"] = novo
                st.session_state["drc"] = novo["drc"]
                st.session_state.pop("drc_conflitos", None)
                st.session_state["rev"] += 1
                st.session_state["mensagem"] = "DRC atualizado, mantendo as suas edições."
                st.rerun()
            if c2.button("Substituir pelo conteúdo gerado", key=k("drc_sobre"), width="stretch", type="primary"):
                novo, rel = aplicar_drc(p, sobrescrever=True)
                st.session_state["proc"] = novo
                st.session_state["drc"] = novo["drc"]
                st.session_state.pop("drc_conflitos", None)
                st.session_state["rev"] += 1
                st.session_state["mensagem"] = "DRC atualizado, substituindo as edições anteriores pelo conteúdo gerado."
                st.rerun()
            if c3.button("Cancelar", key=k("drc_cancel"), width="stretch"):
                st.session_state.pop("drc_conflitos", None)
                st.rerun()
        with st.popover("Ver mapeamento"):
            st.dataframe(pd.DataFrame([{"Destino no DRC": c["rotulo"], "Fontes": ", ".join(_fonte_txt(f) for f in c["fontes"])}
                                       for c in MAPEAMENTO["campos"]]), hide_index=True, width="stretch")


def _fonte_txt(f):
    if "pergunta" in f:
        return "entrevista " + f["pergunta"]
    if f.get("origem") == "resposta":
        return "entrevista " + f["pergunta"]
    if f.get("origem") == "dfd":
        return "DFD " + f["campo"]
    if f.get("origem") == "ata":
        return "ata " + f["campo"]
    return f.get("origem", "")


def _aplicar_sem_conflitos(p):
    """Aplica a geração preservando os campos/tabelas em conflito."""
    from .mapeamento import _get, _set, _norm_linhas
    plano = planejar_drc(p)
    conflitos = plano["conflitos"]
    destinos = {c["destino"] for c in conflitos}
    guardados_campos = {d: _get(p["drc"], d) for d in destinos if "." in d}
    guardados_tab = {d: _norm_linhas(d, p["drc"].get(d, [])) for d in destinos if "." not in d and d in p["drc"]}
    novo, rel = aplicar_drc(p, sobrescrever=True)
    for d, v in guardados_campos.items():
        _set(novo["drc"], d, v)
        if d in novo["drc_instantaneo"].get("campos", {}):
            # mantém o instantâneo antigo para o conflito continuar sendo reconhecido depois
            pass
    for d, v in guardados_tab.items():
        novo["drc"][d] = v
    # restaura no instantâneo os valores anteriores dos itens preservados, para que continuem "editados"
    inst_antes = p.get("drc_instantaneo") or {}
    for d in guardados_campos:
        if d in inst_antes.get("campos", {}):
            novo["drc_instantaneo"]["campos"][d] = inst_antes["campos"][d]
        else:
            novo["drc_instantaneo"]["campos"].pop(d, None)
    for d in guardados_tab:
        if d in inst_antes.get("tabelas", {}):
            novo["drc_instantaneo"]["tabelas"][d] = inst_antes["tabelas"][d]
    pend_conf = {c["destino"] for c in conflitos if c["tipo"] == "pendencia"}
    if pend_conf:
        antes = {l.get("id"): l for l in p["drc"].get("pendencias", [])}
        lista = [l for l in novo["drc"]["pendencias"] if l.get("id") not in pend_conf]
        for pid in pend_conf:
            if pid in antes:
                lista.append(antes[pid])
        novo["drc"]["pendencias"] = lista
    return novo, rel
