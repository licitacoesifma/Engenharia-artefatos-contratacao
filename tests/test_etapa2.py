"""Testes da Etapa 2: DFD, triagem, entrevista, ata, migração, mapeamento para o DRC e PDFs."""
import copy
import json
from pathlib import Path

import pytest

from app.mapeamento import MAPEAMENTO, aplicar_drc, gerar_conteudo_drc, planejar_drc
from app.pdf_drc import MODO_ASSINATURA, MODO_RASCUNHO
from app.pdf_documentos import gerar_pdf_ata, gerar_pdf_dfd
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
def test_roteiro_tem_48_perguntas_em_11_blocos():
    assert len(ROTEIRO["blocos"]) == 11
    assert len(perguntas_entrevista()) == 48
    assert len(perguntas_entrevista(tipo="Bem comum")) == 52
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
    assert prog["total"] == 52 and prog["tipo"] == "Bem comum"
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
def test_pdf_dfd(proc, modo):
    dados = gerar_pdf_dfd(proc, modo)
    assert dados[:4] == b"%PDF"
    t = texto_pdf(dados)
    assert "Documento de Formalização da Demanda" in t
    assert "10.947/2022" in t
    assert "Assinaturas" in t
    assert "Servidora Exemplo A" in t


@pytest.mark.parametrize("modo", [MODO_RASCUNHO, MODO_ASSINATURA])
def test_pdf_ata(proc, modo):
    dados = gerar_pdf_ata(proc, modo)
    assert dados[:4] == b"%PDF"
    t = texto_pdf(dados)
    assert "Ata de Elicitação" in t
    assert "Assinaturas" in t
    assert "Servidor Exemplo B" in t


def test_pdf_dfd_assinatura_incompleto_lista_pendencias():
    p = novo_processo()
    t = texto_pdf(gerar_pdf_dfd(p, MODO_ASSINATURA))
    assert "Pendências na data da emissão" in t
    t2 = texto_pdf(gerar_pdf_ata(p, MODO_ASSINATURA))
    assert "Pendências na data da emissão" in t2


# ---------------- app ----------------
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


def test_pdf_sem_membros_tem_linhas_em_branco_equipe_requisitante():
    p = novo_processo()
    for gerar in (gerar_pdf_dfd, gerar_pdf_ata):
        t = texto_pdf(gerar(p, MODO_ASSINATURA))
        assert t.count("Equipe requisitante") >= 2
        assert "Nome: ______________________" in t


def test_pdf_exemplo_assinado_pela_equipe_requisitante(proc):
    for gerar in (gerar_pdf_dfd, gerar_pdf_ata):
        t = texto_pdf(gerar(proc, MODO_ASSINATURA))
        assert "Equipe requisitante" in t
        assert "Servidora Exemplo A" in t
    assert "Servidor Exemplo E" in texto_pdf(gerar_pdf_dfd(proc, MODO_ASSINATURA))
    assert "Servidor Exemplo B" in texto_pdf(gerar_pdf_ata(proc, MODO_ASSINATURA))


def test_gerar_ata_usa_equipe_do_dfd():
    p = novo_processo()
    p["dfd"]["participantes"] = [{"papel": "Equipe requisitante", "nome": "Pessoa A", "cargo": "Cargo A", "data": ""}]
    p["entrevista"]["demandante"] = "Outra pessoa"
    ata = gerar_ata(p)
    assert [x["nome"] for x in ata["participantes"]] == ["Pessoa A"]


def test_pdf_dfd_nao_diz_documento_de_trabalho(proc):
    t = texto_pdf(gerar_pdf_dfd(proc, MODO_ASSINATURA))
    assert "Documento de trabalho" not in t
    assert "PGC/Compras.gov.br" not in t
    assert "10.947/2022" in t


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
