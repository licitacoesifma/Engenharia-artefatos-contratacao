"""Testes da Etapa 2: DFD, triagem, entrevista, ata, migração, mapeamento para o DRC e PDFs."""
import copy
import json
from pathlib import Path

import pytest

from app.mapeamento import MAPEAMENTO, aplicar_drc, gerar_conteudo_drc, planejar_drc
from app.pdf_drc import MODO_ASSINATURA, MODO_RASCUNHO
from app.pdf_documentos import gerar_pdf_ata
from app.processo import (
    ROTEIRO, gerar_ata, novo_processo, pendencias_entrevista, perguntas_entrevista,
    processo_de_json, processo_para_json, progresso_entrevista, resultado_triagem,
    validar_ata, validar_dfd,
)
from app.rascunho import RascunhoInvalido
from app.validacao import criticos, validar

RAIZ = Path(__file__).resolve().parents[1]
EXEMPLO = RAIZ / "exemplos" / "processo-exemplo-ficticio.json"
EXEMPLO_E1 = RAIZ / "exemplos" / "drc-exemplo-ficticio.json"


def texto_pdf(dados: bytes) -> str:
    import io
    from pypdf import PdfReader
    return "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(dados)).pages)


@pytest.fixture
def proc():
    p, _ = processo_de_json(EXEMPLO.read_bytes())
    return p


# ---------------- roteiro ----------------
def test_roteiro_tem_54_perguntas_em_11_blocos():
    assert len(ROTEIRO["blocos"]) == 11
    assert len(perguntas_entrevista()) == 54
    assert len(perguntas_entrevista(tipo="Bem comum")) == 58
    assert len(ROTEIRO["triagem"]) == 5
    assert len(ROTEIRO["sinais_alerta"]) == 7


def test_roteiro_reduzido():
    blocos = {p["bloco"] for p in perguntas_entrevista(reduzido=True)}
    assert blocos <= set(ROTEIRO["blocos_reduzidos"])


# ---------------- DFD ----------------
def test_dfd_exemplo_sem_criticos(proc):
    assert not [p for p in validar_dfd(proc["dfd"]) if p["gravidade"] == "critico"]


def test_dfd_vazio_aponta_campos_do_art_8():
    probs = validar_dfd(novo_processo()["dfd"])
    crit = [p for p in probs if p["gravidade"] == "critico"]
    assert {p["secao"] for p in crit} >= {"Art. 8º, I", "Art. 8º, II", "Art. 8º, V", "Art. 8º, VI", "Art. 8º, VIII"}


def test_dfd_prioridade_e_objeto_longo(proc):
    d = copy.deepcopy(proc["dfd"])
    d["prioridade"] = "Urgente"
    d["descricao_objeto"] = "x" * 250
    codigos = {p["codigo"] for p in validar_dfd(d)}
    assert {"dfd_prioridade_invalida", "dfd_objeto_longo"} <= codigos


# ---------------- triagem ----------------
@pytest.mark.parametrize("t1,t2,t3,t4,esperado", [
    ("Sim, prevista no PCA", "Sim, bem comum", "Não", "Sim", "seguir"),
    ("Sim, prevista no PCA", "Sim, serviço comum", "Sim: aplicar roteiro reduzido (blocos B, C, E e K)", "Sim", "seguir_reduzido"),
    ("Não, e não há justificativa", "Sim, bem comum", "Não", "Sim", "ajustar"),
    ("Não sei", "Sim, bem comum", "Não", "Sim", "ajustar"),
    ("Sim, prevista no PCA", "Sim, bem comum", "Não", "Não", "ajustar"),
    ("Sim, prevista no PCA", "Não: obra/engenharia, TIC, publicidade ou diálogo competitivo", "Não", "Sim", "outro"),
])
def test_resultado_triagem(t1, t2, t3, t4, esperado):
    t = novo_processo()["triagem"]
    for q, v in zip(("T1", "T2", "T3", "T4"), (t1, t2, t3, t4)):
        t[q]["resposta"] = v
    assert resultado_triagem(t)["sugerido"] == esperado


def test_triagem_manual_prevalece():
    t = novo_processo()["triagem"]
    t["T2"]["resposta"] = "Sim, bem comum"
    t["resultado_manual"] = "ajustar"
    assert resultado_triagem(t)["final"] == "ajustar"


# ---------------- entrevista ----------------
def test_progresso_e_pendencias(proc):
    prog = progresso_entrevista(proc)
    assert prog["total"] == 58 and prog["tipo"] == "Bem comum"
    p = copy.deepcopy(proc)
    p["entrevista"]["respostas"]["C2"]["nao_sei"] = True
    pend = pendencias_entrevista(p)
    assert any(x["id"] == "PEN-C2" for x in pend)


def test_pendencia_vai_para_ata_e_drc(proc):
    p = copy.deepcopy(proc)
    p["entrevista"]["respostas"]["C2"]["nao_sei"] = True
    p["ata"] = gerar_ata(p)
    assert "PENDÊNCIA" in p["ata"]["resultado"]
    assert "PEN-C2" in p["ata"]["pendencias"]
    novo, _ = aplicar_drc(p, sobrescrever=True)
    assert any(l["id"] == "PEN-C2" for l in novo["drc"]["pendencias"])


# ---------------- ata ----------------
def test_ata_exemplo_sem_criticos(proc):
    assert not [x for x in validar_ata(proc) if x["gravidade"] == "critico"]


def test_gerar_ata_usa_respostas_literais(proc):
    ata = gerar_ata(proc)
    b1 = proc["entrevista"]["respostas"]["B1"]["resposta"]
    assert b1 and b1 in ata["problema"]
    assert ata["demandante"] == proc["entrevista"]["demandante"]


# ---------------- JSON e migração ----------------
def test_processo_json_ida_e_volta(proc):
    txt = processo_para_json(proc)
    env = json.loads(txt)
    assert env["schema"] == "processo-contratacao" and env["schema_version"] == 2
    assert {"dfd", "triagem", "entrevista", "ata", "drc"} <= set(env)
    novo, msg = processo_de_json(txt)
    assert novo["dfd"] == proc["dfd"]
    assert novo["entrevista"]["respostas"] == proc["entrevista"]["respostas"]
    assert novo["ata"] == proc["ata"]
    assert novo["drc"] == proc["drc"]


def test_migracao_esquema_1_para_2():
    antigo = json.loads(EXEMPLO_E1.read_text(encoding="utf-8"))
    p, msg = processo_de_json(EXEMPLO_E1.read_bytes())
    assert p["schema_version"] == 2 and p["origem"] == "migrado do esquema 1"
    assert "migrado" in msg
    assert p["drc"]["identificacao"] == antigo["drc"]["identificacao"]
    assert p["drc"]["requisitos_funcionais"] == antigo["drc"]["requisitos_funcionais"]
    assert not criticos(validar(p["drc"]))
    assert p["dfd"]["justificativa"] == "" and p["entrevista"]["respostas"] == {}
    # o migrado pode ser salvo como esquema 2 e recarregado
    p2, _ = processo_de_json(processo_para_json(p))
    assert p2["drc"] == p["drc"]


def test_json_invalido_e_esquema_futuro():
    with pytest.raises(RascunhoInvalido):
        processo_de_json("{nao é json")
    with pytest.raises(RascunhoInvalido):
        processo_de_json(json.dumps({"schema": "processo-contratacao", "schema_version": 99}))


# ---------------- mapeamento para o DRC ----------------
def test_mapeamento_documentado():
    assert MAPEAMENTO["campos"] and MAPEAMENTO["tabelas"]
    for c in MAPEAMENTO["campos"]:
        assert c["destino"] and c["rotulo"] and c["fontes"]


def test_mapeamento_preenche_drc(proc):
    g = gerar_conteudo_drc(proc)
    assert g["campos"]["problema.problema"]
    assert g["tabelas"]["requisitos_funcionais"]
    assert g["tabelas"]["itens"]
    p = novo_processo()
    p["dfd"], p["triagem"], p["entrevista"], p["ata"] = proc["dfd"], proc["triagem"], proc["entrevista"], proc["ata"]
    novo, rel = aplicar_drc(p)
    assert rel["aplicado"]
    assert novo["drc"]["problema"]["problema"] == g["campos"]["problema.problema"]
    assert novo["drc"]["identificacao"]["tipo_contratacao"] == "Bem comum"
    assert any(l.get("memoria") for l in novo["drc"]["itens"])


def test_mapeamento_nao_sobrescreve_edicao_sem_confirmacao(proc):
    p = copy.deepcopy(proc)
    p["drc"]["problema"]["problema"] = "Texto editado pela equipe"
    assert planejar_drc(p)["conflitos"]
    novo, rel = aplicar_drc(p)
    assert not rel["aplicado"]
    assert novo["drc"]["problema"]["problema"] == "Texto editado pela equipe"
    novo, rel = aplicar_drc(p, sobrescrever=True)
    assert rel["aplicado"]
    assert novo["drc"]["problema"]["problema"] != "Texto editado pela equipe"


def test_mapeamento_mantem_linhas_manuais(proc):
    p = novo_processo()
    p["dfd"], p["entrevista"] = proc["dfd"], proc["entrevista"]
    manual = dict(p["drc"]["riscos"][0]) if p["drc"]["riscos"] else None
    from app.modelo import linha_vazia
    linha = linha_vazia("riscos")
    linha.update({"id": "R-MAN", "risco": "Risco digitado à mão"})
    p["drc"]["riscos"] = [linha]
    novo, _ = aplicar_drc(p)
    assert any(l.get("risco") == "Risco digitado à mão" for l in novo["drc"]["riscos"])
    novo2, rel = aplicar_drc(novo)
    assert any(l.get("risco") == "Risco digitado à mão" for l in novo2["drc"]["riscos"])


def test_pendencia_resolvida_sai_do_drc(proc):
    p = copy.deepcopy(proc)
    p["entrevista"]["respostas"]["C2"]["nao_sei"] = True
    p, _ = aplicar_drc(p)
    assert any(l["id"] == "PEN-C2" for l in p["drc"]["pendencias"])
    p["entrevista"]["respostas"]["C2"].update({"nao_sei": False, "resposta": "Indicador: pontos funcionando"})
    p, _ = aplicar_drc(p)
    assert not any(l["id"] == "PEN-C2" for l in p["drc"]["pendencias"])


# ---------------- PDFs ----------------
@pytest.mark.parametrize("modo", [MODO_RASCUNHO, MODO_ASSINATURA])
def test_pdf_ata(proc, modo):
    dados = gerar_pdf_ata(proc, modo)
    assert dados[:4] == b"%PDF"
    t = texto_pdf(dados)
    assert "Ata de Elicitação" in t
    assert "Assinaturas" in t
    assert "Servidor Exemplo B" in t


def _ir(at, etapa):
    [b for b in at.button if b.key == "nav_" + etapa][0].click().run()


def test_app_navega_todas_as_etapas():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    [b for b in at.button if b.label == "Exemplo"][0].click().run()
    for etapa in ["DFD", "Triagem", "Entrevista", "Ata", "DRC"]:
        _ir(at, etapa)
        assert not at.exception, (etapa, at.exception)


def test_app_entrevista_nao_sei_gera_pendencia():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    _ir(at, "Entrevista")
    [c for c in at.checkbox if c.label == "Não sei / pendência"][0].check().run()
    [b for b in at.button if b.label == "Próxima →"][0].click().run()
    assert not at.exception
    p = at.session_state["proc"]
    assert p["entrevista"]["respostas"]["A1"]["nao_sei"] is True
    from app.processo import pendencias_entrevista as pe
    assert any(x["id"] == "PEN-A1" for x in pe(p))


def test_app_botao_gerar_drc_pede_confirmacao_em_conflito():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    [b for b in at.button if b.label == "Exemplo"][0].click().run()
    _ir(at, "DRC")
    [t for t in at.text_area if t.label.startswith("Problema")][0].set_value("Editado pelo usuário").run()
    [b for b in at.button if b.label == "Gerar/atualizar DRC a partir da entrevista"][0].click().run()
    assert not at.exception
    assert any(b.label == "Manter minhas edições" for b in at.button)
    [b for b in at.button if b.label == "Manter minhas edições"][0].click().run()
    assert at.session_state["proc"]["drc"]["problema"]["problema"] == "Editado pelo usuário"


def test_app_carrega_rascunho_etapa_1():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    p, _ = processo_de_json(EXEMPLO_E1.read_bytes())
    at.session_state["proc"] = p
    at.run()
    assert not at.exception
    assert at.session_state["proc"]["drc"]["identificacao"]["nome"]


# ---------------- decisões após a Etapa 2: DFD do processo e equipe requisitante ----------------
def test_assinaturas_padrao_equipe_requisitante():
    p = novo_processo()
    for partes in (p["dfd"]["participantes"], p["ata"]["participantes"]):
        assert partes and all(x["papel"] == "Equipe requisitante" and not x["nome"] for x in partes)


def test_gerar_ata_usa_equipe_do_dfd():
    p = novo_processo()
    p["dfd"]["participantes"] = [{"papel": "Equipe requisitante", "nome": "Pessoa A", "cargo": "Cargo A", "data": ""}]
    p["entrevista"]["demandante"] = "Outra pessoa"
    ata = gerar_ata(p)
    assert [x["nome"] for x in ata["participantes"]] == ["Pessoa A"]


def test_hash_do_processo_estavel(proc):
    from app.processo import hash_conteudo_processo
    import time
    h1 = hash_conteudo_processo(proc)
    time.sleep(1.1)
    assert hash_conteudo_processo(proc) == h1
    proc["dfd"]["numero"] = "outro"
    assert hash_conteudo_processo(proc) != h1


def test_pendencias_da_entrevista_continuam_nao_criticas(proc):
    p = copy.deepcopy(proc)
    for pid in ("B1", "C2", "D1"):
        p["entrevista"]["respostas"][pid]["nao_sei"] = True
    pend = pendencias_entrevista(p)
    assert pend and all(x["critica"] == "não" for x in pend)


# ---------------- importação do DFD do Compras.gov.br ----------------
DFD_SINTETICO = RAIZ / "tests" / "dados" / "dfd-comprasgov-sintetico-ficticio.pdf"
DFD_REAL = Path("/workspace/dfd-real/dfd-comprasgov.pdf")


def test_importacao_pdf_sintetico():
    from app.importar_dfd import extrair_dfd_comprasgov
    r = extrair_dfd_comprasgov(DFD_SINTETICO.read_bytes())
    c = r["campos"]
    assert c["numero"] == "12/2026"
    assert c["area_requisitante"] == "Departamento de Ensino do Campus Exemplo (fictício)"
    assert c["data_conclusao"] == "15/02/2027"
    assert c["uasg"] == "158000"
    assert c["editado_por"] == "SERVIDORA EXEMPLO A"
    assert c["descricao_objeto"].startswith("Aquisição de bebedouros")
    assert "interditados" in c["justificativa_prioridade"]
    assert "três turnos" in c["justificativa"]
    assert [(i["tipo"], i["classe_pdm"], i["quantidade"], i["valor_unitario"], i["valor_total"]) for i in r["itens"]] == [
        ("Material", "BEBEDOUROS", "12,00", "3.200,00", "38.400,00"),
        ("Material", "PURIFICADORES DE ÁGUA", "3,00", "1.500,00", "4.500,00"),
    ]
    assert r["itens"][0]["descricao"] == "Coluna"
    assert r["demandante"]["nome"] == "SERVIDOR EXEMPLO E"
    assert r["responsavel_lancamento"]["nome"] == "SERVIDORA EXEMPLO A"
    assert [x["cargo"] for x in r["responsaveis"]] == ["Chefe do Departamento de Ensino", "Diretor de Ensino"]
    assert r["valor_total"] == 42900.0
    assert r["nao_encontrados"] == []
    assert r["paginas_ignoradas"] == 1  # página de autenticação do SUAP


def test_importacao_registra_arquivo_e_preenche_dfd():
    import base64
    from app.importar_dfd import aplicar_importacao, extrair_dfd_comprasgov, pdf_original
    from app.processo import normalizar_dfd
    dados = DFD_SINTETICO.read_bytes()
    dfd = aplicar_importacao(novo_processo()["dfd"], extrair_dfd_comprasgov(dados), dados, "dfd-sintetico.pdf")
    dfd = normalizar_dfd(dfd)
    assert dfd["numero"] == "12/2026"
    assert dfd["demandante"] == "SERVIDOR EXEMPLO E"
    assert dfd["area_responsavel"].endswith("SERVIDOR EXEMPLO E")
    assert dfd["estimativa_valor"] == "R$ 42.900,00"
    assert dfd["responsaveis"][1]["papel"] == "Demandante do Serviço"
    assert dfd["importacao"]["arquivo_nome"] == "dfd-sintetico.pdf"
    assert dfd["importacao"]["numero_dfd"] == "12/2026"
    assert base64.b64decode(dfd["importacao"]["pdf_base64"]) == dados
    assert pdf_original(dfd) == dados
    # ida e volta pelo JSON do processo mantém o arquivo original
    p = novo_processo()
    p["dfd"] = dfd
    p2, _ = processo_de_json(processo_para_json(p))
    assert p2["dfd"] == dfd


def test_arquivos_esquema_2_sem_importacao_continuam_valendo(proc):
    assert proc["dfd"]["importacao"]["arquivo_nome"] == ""
    assert proc["dfd"]["numero"] == "12/2026"


def test_importacao_pdf_invalido():
    from app.importar_dfd import DFDImportacaoErro, extrair_dfd_comprasgov
    with pytest.raises(DFDImportacaoErro):
        extrair_dfd_comprasgov(b"isto nao e um pdf")
    outro = gerar_pdf_ata(novo_processo(), MODO_ASSINATURA)
    with pytest.raises(DFDImportacaoErro):
        extrair_dfd_comprasgov(outro)


def test_prioridade_ausente_no_pdf_importado_e_aviso():
    from app.importar_dfd import aplicar_importacao, extrair_dfd_comprasgov
    dados = DFD_SINTETICO.read_bytes()
    dfd = aplicar_importacao(novo_processo()["dfd"], extrair_dfd_comprasgov(dados), dados, "x.pdf")
    probs = validar_dfd(dfd)
    assert not dfd["prioridade"]
    assert not [x for x in probs if x["gravidade"] == "critico"]
    assert any(x["codigo"] == "dfd_prioridade_ausente_pdf" for x in probs)
    # sem importação, prioridade vazia continua crítica
    assert any(x["codigo"] == "dfd_campo_obrigatorio" and x["secao"] == "Art. 8º, VI"
               for x in validar_dfd(novo_processo()["dfd"]))


def test_app_nao_exporta_pdf_do_dfd():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception
    rotulos = [b.label for b in at.get("download_button")]
    assert not any("assinatura" in r for r in rotulos)
    assert any("Importar DFD (Compras.gov.br)" in b.label for b in at.button)


def test_itens_importados_alimentam_drc():
    from app.importar_dfd import aplicar_importacao, extrair_dfd_comprasgov
    from app.mapeamento import gerar_conteudo_drc
    dados = DFD_SINTETICO.read_bytes()
    p = novo_processo()
    p["dfd"] = aplicar_importacao(p["dfd"], extrair_dfd_comprasgov(dados), dados, "x.pdf")
    g = gerar_conteudo_drc(p)
    assert len(g["tabelas"]["itens"]) == 2


@pytest.mark.skipif(not DFD_REAL.exists(), reason="PDF real do DFD não disponível (não versionado)")
def test_importacao_pdf_real_local():
    from app.importar_dfd import extrair_dfd_comprasgov
    r = extrair_dfd_comprasgov(DFD_REAL.read_bytes())
    assert r["campos"]["numero"]
    assert r["campos"]["data_conclusao"]
    assert r["itens"] and all(i["quantidade"] and i["valor_unitario"] for i in r["itens"])
    assert r["demandante"] and r["responsavel_lancamento"]
    assert r["paginas_ignoradas"] >= 1


# ---------------- origem das perguntas ----------------
TIPOS_ORIGEM = {"norma", "técnica", "prática"}


def _itens_roteiro():
    itens = [(t["id"], t) for t in ROTEIRO["triagem"]]
    for b in ROTEIRO["blocos"]:
        itens += [(q["id"], q) for q in b["perguntas"] + b.get("perguntas_adicionais", [])]
        itens += [(f["id"], f) for f in b["fechamento"] if isinstance(f, dict)]
    itens += [(s["id"], s) for s in ROTEIRO["sinais_alerta"]]
    return itens


def test_toda_pergunta_tem_origem():
    itens = _itens_roteiro()
    assert len(itens) == 5 + 54 + 8 + 4 + 7
    assert len(next(b for b in ROTEIRO["blocos"] if b["bloco"] == "K")["fechamento"]) == 4
    for ident, item in itens:
        assert item.get("origem", "").strip(), ident
        assert item.get("tipo_origem") in TIPOS_ORIGEM, ident
        if item["tipo_origem"] == "norma":
            assert "art." in item["origem"] or "IN SEGES" in item["origem"], ident
        if item["tipo_origem"] == "técnica":
            assert item["origem"].startswith("Técnica de engenharia de requisitos:"), ident


def test_perguntas_da_entrevista_levam_origem():
    for tipo in ("", "Bem comum", "Serviço comum"):
        for q in perguntas_entrevista(tipo=tipo):
            assert q.get("origem") and q.get("tipo_origem") in TIPOS_ORIGEM, q["id"]


def test_roteiro_md_tem_coluna_origem():
    md = (RAIZ / "docs" / "roteiro-elicitacao-mvp.md").read_text(encoding="utf-8")
    assert md.count("| Origem |") >= 10
    for ident, item in _itens_roteiro():
        assert item["origem"] in md, ident


def test_app_mostra_origem_da_pergunta():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=60).run()
    _ir(at, "Entrevista")
    assert not at.exception
    rotulos = [e.label for e in at.expander]
    assert "Origem desta pergunta" in rotulos
    a1 = next(q for q in perguntas_entrevista() if q["id"] == "A1")
    assert any(a1["origem"] in c.value for c in at.caption)


# ---------------- mudanças aprovadas após o cruzamento com o TCU (15/12/2026) ----------------
def _antigo_com_g5(**campos):
    dados = json.loads(EXEMPLO.read_text(encoding="utf-8"))
    resp = dados["entrevista"]["respostas"]
    for k in ("G5a", "G5b", "G5c", "G5d", "G6", "G7", "B7"):
        resp.pop(k, None)
    base = {"resposta": "", "nao_sei": False, "observacao": "", "pulada": False, "motivo_pulo": ""}
    base.update(campos)
    resp["G5"] = base
    return json.dumps(dados, ensure_ascii=False).encode("utf-8")


def test_roteiro_desdobra_g5_e_inclui_novas_perguntas():
    ids = [q["id"] for q in perguntas_entrevista(tipo="Bem comum")]
    assert "G5" not in ids
    assert ids[ids.index("G4") + 1: ids.index("H1")] == ["G5a", "G5b", "G5c", "G5d", "G6", "G7"]
    assert "B7" in ids
    b2 = next(q for q in perguntas_entrevista() if q["id"] == "B2")
    assert "Como cada grupo afetado vê o problema?" in b2["pergunta"]
    g3 = next(q for q in perguntas_entrevista() if q["id"] == "G3")
    assert "Quais são e quantos são" in g3["pergunta"]


def test_json_antigo_com_resposta_em_g5_carrega():
    p, msg = processo_de_json(_antigo_com_g5(resposta="Pode ser dividido em dois itens.", observacao="dito pelo demandante"))
    r = p["entrevista"]["respostas"]
    assert r["G5a"]["resposta"] == "Pode ser dividido em dois itens."
    assert "dito pelo demandante" in r["G5a"]["observacao"]
    assert "antiga pergunta G5" in r["G5a"]["observacao"]
    assert r["G5"]["resposta"] == "Pode ser dividido em dois itens."
    assert "G5b" not in r
    # salvar e carregar de novo não duplica a nota
    p2, _ = processo_de_json(processo_para_json(p))
    assert p2["entrevista"]["respostas"]["G5a"]["observacao"].count("antiga pergunta G5") == 1
    # a resposta antiga chega ao DRC pelo campo de parcelamento
    g = gerar_conteudo_drc(p2)
    assert g["campos"]["alternativas_extra.parcelamento"] == "Viabilidade técnica: Pode ser dividido em dois itens."
    # e vai para a ata
    assert "[G5a] Pode ser dividido em dois itens." in gerar_ata(p2)["alternativas"]


def test_json_antigo_com_g5_nao_sei_vira_pendencia_em_g5a():
    p, _ = processo_de_json(_antigo_com_g5(nao_sei=True))
    assert p["entrevista"]["respostas"]["G5a"]["nao_sei"] is True
    assert any(x["id"] == "PEN-G5a" for x in pendencias_entrevista(p))


def test_respostas_novas_alimentam_o_drc(proc):
    g = gerar_conteudo_drc(proc)
    assert "Interesse público: " + proc["entrevista"]["respostas"]["B7"]["resposta"] in g["campos"]["problema.problema"]
    parc = g["campos"]["alternativas_extra.parcelamento"]
    for rotulo in ("Viabilidade técnica:", "Viabilidade econômica:", "Escala:", "Mercado e competição:"):
        assert rotulo in parc
    alts = [l.get("alternativa", "") for l in g["tabelas"]["alternativas"]]
    assert any(a.startswith("Modelos de oferta do mercado:") for a in alts)
    assert any(l.get("referencia_preco") == proc["entrevista"]["respostas"]["G7"]["resposta"] for l in g["tabelas"]["alternativas"])
