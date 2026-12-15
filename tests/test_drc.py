import copy
import io
import json
import sys
from pathlib import Path

import pytest
from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.modelo import hash_conteudo, novo_drc  # noqa: E402
from app.pdf_drc import MODO_ASSINATURA, MODO_RASCUNHO, AssinaturaBloqueada, gerar_pdf  # noqa: E402
from app.rascunho import RascunhoInvalido, de_json, para_json  # noqa: E402
from app.validacao import criticos, pode_gerar_assinatura, validar  # noqa: E402

EXEMPLO = RAIZ / "exemplos" / "drc-exemplo-ficticio.json"
REGRAS = RAIZ / "app" / "dados" / "regras_etp.json"


@pytest.fixture
def exemplo():
    return de_json(EXEMPLO.read_bytes())


def codigos(problemas, gravidade=None):
    return {p["codigo"] for p in problemas if gravidade is None or p["gravidade"] == gravidade}


def texto_pdf(dados: bytes) -> str:
    return "\n".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(dados)).pages)


# ---------------- validação ----------------
def test_exemplo_completo_sem_criticos(exemplo):
    problemas = validar(exemplo)
    assert criticos(problemas) == [], problemas
    assert pode_gerar_assinatura(problemas)


def test_drc_vazio_tem_criticos():
    c = codigos(criticos(validar(novo_drc())))
    assert {"campo_obrigatorio", "sem_resultados", "sem_requisitos", "sem_itens", "sem_participantes"} <= c


def test_requisito_essencial_sem_criterio(exemplo):
    d = copy.deepcopy(exemplo)
    d["requisitos_funcionais"][0]["criterio_aceitacao"] = ""
    c = criticos(validar(d))
    assert "essencial_sem_criterio" in codigos(c)
    assert any("REQ-001" in p["mensagem"] for p in c)


def test_requisito_essencial_removido_nao_bloqueia(exemplo):
    d = copy.deepcopy(exemplo)
    d["requisitos_funcionais"][0]["criterio_aceitacao"] = ""
    d["requisitos_funcionais"][0]["status"] = "removido"
    assert "essencial_sem_criterio" not in codigos(validar(d))


def test_item_sem_memoria(exemplo):
    d = copy.deepcopy(exemplo)
    d["itens"][1]["memoria"] = "   "
    assert "item_sem_memoria" in codigos(criticos(validar(d)))


def test_pendencia_critica_aberta_bloqueia(exemplo):
    d = copy.deepcopy(exemplo)
    d["pendencias"][0]["critica"] = "sim"
    assert "pendencia_critica_aberta" in codigos(criticos(validar(d)))
    d["pendencias"][0]["situacao"] = "resolvida em 12/12/2026"
    assert "pendencia_critica_aberta" not in codigos(criticos(validar(d)))


def test_pendencia_nao_critica_aberta_nao_bloqueia(exemplo):
    assert "pendencia_critica_aberta" not in codigos(validar(exemplo))


@pytest.mark.parametrize("campo", [("problema", "problema"), ("riscos", None)])
def test_preencher_remanescente(exemplo, campo):
    d = copy.deepcopy(exemplo)
    secao, chave = campo
    if chave:
        d[secao][chave] += " [PREENCHER: detalhar]"
    else:
        d[secao][0]["tratamento"] = "[preencher: responsável]"
    assert "preencher_remanescente" in codigos(criticos(validar(d)))


def test_campo_obrigatorio_vazio(exemplo):
    d = copy.deepcopy(exemplo)
    d["identificacao"]["unidade_demandante"] = ""
    d["problema"]["impacto_nao_contratar"] = ""
    c = [p for p in criticos(validar(d)) if p["codigo"] == "campo_obrigatorio"]
    assert len(c) == 2
    assert all(p["motivo"] for p in c)


def test_sem_demandante_entre_participantes(exemplo):
    d = copy.deepcopy(exemplo)
    d["participantes"][0]["papel"] = "Outro"
    assert "sem_demandante" in codigos(criticos(validar(d)))


def test_todo_problema_tem_motivo_e_secao(exemplo):
    d = novo_drc()
    for p in validar(d) + validar(exemplo):
        assert p["motivo"] and p["secao"] and p["mensagem"]
        assert p["gravidade"] in ("critico", "aviso")


# ---------------- JSON ----------------
def test_json_ida_e_volta(exemplo):
    texto = para_json(exemplo)
    envelope = json.loads(texto)
    assert envelope["schema"] == "drc"
    assert envelope["schema_version"] == 1
    volta = de_json(texto)
    assert volta == exemplo
    assert hash_conteudo(volta) == hash_conteudo(exemplo)


def test_json_ida_e_volta_bytes(exemplo):
    assert de_json(para_json(exemplo).encode("utf-8")) == exemplo


def test_json_invalido():
    with pytest.raises(RascunhoInvalido):
        de_json("{isto não é json")
    with pytest.raises(RascunhoInvalido):
        de_json(json.dumps({"foo": "bar"}))
    with pytest.raises(RascunhoInvalido):
        de_json(json.dumps({"schema": "etp", "schema_version": 1, "drc": {"problema": {}}}))


def test_json_esquema_mais_novo(exemplo):
    env = json.loads(para_json(exemplo))
    env["schema_version"] = 99
    with pytest.raises(RascunhoInvalido, match="mais nova"):
        de_json(json.dumps(env))


def test_hash_muda_com_conteudo(exemplo):
    d = copy.deepcopy(exemplo)
    d["problema"]["problema"] += " Alterado."
    assert hash_conteudo(d) != hash_conteudo(exemplo)


# ---------------- PDF ----------------
def test_pdf_rascunho_com_pendencias_tem_marca():
    dados = gerar_pdf(novo_drc(), MODO_RASCUNHO)
    assert dados.startswith(b"%PDF")
    t = texto_pdf(dados)
    assert "RASCUNHO" in t
    assert "INSTITUTO FEDERAL" in t


def test_pdf_assinatura_do_exemplo(exemplo):
    dados = gerar_pdf(exemplo, MODO_ASSINATURA)
    t = texto_pdf(dados)
    assert "Versão para assinatura" in t
    assert "RASCUNHO" not in t
    assert hash_conteudo(exemplo) in t
    assert "1.0 — validado" in t
    for nome in ("Servidora Exemplo A", "Servidor Exemplo B", "Servidor Exemplo C"):
        assert nome in t
    for secao in ("1. Problema e necessidade", "4. Quantitativos e memória de cálculo",
                  "10. Matriz de rastreabilidade", "12. Validação e histórico de versões", "Assinaturas"):
        assert secao in t


def _incompleto(exemplo):
    d = copy.deepcopy(exemplo)
    d["itens"][0]["memoria"] = ""
    d["requisitos_funcionais"][0]["criterio_aceitacao"] = ""
    return d


def test_pdf_assinatura_sem_criticos_nao_tem_pendencias(exemplo):
    t = texto_pdf(gerar_pdf(exemplo, MODO_ASSINATURA))
    assert "Pendências na data da emissão" not in t


def test_pdf_assinatura_com_criticos_nao_bloqueia_por_padrao(exemplo):
    from app import pdf_drc
    assert pdf_drc.BLOQUEAR_PDF_COM_CRITICOS is False
    d = _incompleto(exemplo)
    dados = gerar_pdf(d, MODO_ASSINATURA)
    assert dados.startswith(b"%PDF")
    t = texto_pdf(dados)
    assert "Versão para assinatura" in t
    assert "RASCUNHO" not in t
    assert "Pendências na data da emissão" in t
    assert "sem memória de cálculo" in t
    assert "essencial sem critério de aceitação" in t
    # a seção vem antes do quadro de assinaturas
    assert t.index("Pendências na data da emissão") < t.rindex("Assinaturas")


def test_pdf_assinatura_bloqueado_quando_constante_ligada(exemplo, monkeypatch):
    from app import pdf_drc
    monkeypatch.setattr(pdf_drc, "BLOQUEAR_PDF_COM_CRITICOS", True)
    d = _incompleto(exemplo)
    with pytest.raises(AssinaturaBloqueada) as exc:
        pdf_drc.gerar_pdf(d, MODO_ASSINATURA)
    assert "item_sem_memoria" in codigos(exc.value.problemas)
    # sem problemas críticos, continua liberado mesmo com o bloqueio ligado
    assert pdf_drc.gerar_pdf(exemplo, MODO_ASSINATURA).startswith(b"%PDF")
    # o rascunho continua disponível
    assert pdf_drc.gerar_pdf(d, MODO_RASCUNHO).startswith(b"%PDF")


def test_regras_de_validacao_continuam_apontando_criticos(exemplo):
    c = codigos(criticos(validar(_incompleto(exemplo))))
    assert {"item_sem_memoria", "essencial_sem_criterio"} <= c


def _rodapes(dados: bytes) -> list[str]:
    linhas = []
    for pg in PdfReader(io.BytesIO(dados)).pages:
        for linha in (pg.extract_text() or "").splitlines():
            if linha.strip().startswith("DRC versão") and "hash" in linha:
                linhas.append(linha.strip())
    return linhas


def test_rodape_mostra_so_numero_da_versao(exemplo):
    rodapes = _rodapes(gerar_pdf(exemplo, MODO_ASSINATURA))
    assert rodapes
    for linha in rodapes:
        assert linha.startswith("DRC versão 1.0 · hash ")
        assert "validado" not in linha
        assert "Versão para assinatura" in linha
        assert "Página" in linha
    d = copy.deepcopy(exemplo)
    d["identificacao"]["versao_drc"] = "0.1 — rascunho"
    for linha in _rodapes(gerar_pdf(d, MODO_RASCUNHO)):
        assert linha.startswith("DRC versão 0.1 · hash ")
        assert "rascunho ·" not in linha
        assert "RASCUNHO — não vale como versão assinada" in linha


def test_numero_versao():
    from app.pdf_drc import numero_versao
    assert numero_versao("0.1 — rascunho") == "0.1"
    assert numero_versao("1.0 — validado") == "1.0"
    assert numero_versao("2.3") == "2.3"
    assert numero_versao("") == "—"


# ---------------- regras do ETP (Etapa 3) ----------------
def test_regras_etp():
    regras = json.loads(REGRAS.read_text(encoding="utf-8"))
    elementos = regras["elementos"]
    assert len(elementos) == 13
    assert [e["inciso_lei"] for e in elementos] == ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"]
    assert {e["inciso_lei"] for e in elementos if e["obrigatorio"]} == {"I", "IV", "VI", "VIII", "XIII"}


# ---------------- app Streamlit ----------------
def test_app_abre_sem_erro():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=30).run()
    assert not at.exception, at.exception


def _botao_assinatura(at):
    botoes = [b for b in at.get("download_button") if "assinatura" in b.label]
    botoes += [b for b in at.button if "assinatura" in b.label]
    return botoes


def test_app_vazio_permite_pdf_assinatura_com_aviso():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=30).run()
    [b for b in at.button if b.key == "nav_DRC"][0].click().run()
    assert not at.exception, at.exception
    botoes = _botao_assinatura(at)
    assert botoes, "botão da versão para assinatura não encontrado"
    assert all(not b.proto.disabled for b in botoes)
    avisos_tela = " ".join(w.value for w in at.warning)
    assert "Pendências na data da emissão" in avisos_tela


def test_app_exemplo_sem_aviso_de_pendencias():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(RAIZ / "streamlit_app.py"), default_timeout=30).run()
    at.button[[i for i, b in enumerate(at.button) if b.label == "Exemplo"][0]].click().run()
    assert not at.exception, at.exception
    [b for b in at.button if b.key == "nav_DRC"][0].click().run()
    avisos_tela = " ".join(w.value for w in at.warning)
    assert "Pendências na data da emissão" not in avisos_tela
    botoes = _botao_assinatura(at)
    assert botoes and all(not b.proto.disabled for b in botoes)
