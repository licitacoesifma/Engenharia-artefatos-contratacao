"""Processo de contratação (Etapa 2): DFD, triagem, entrevista, ata e DRC num único JSON.

Esquema 2. Arquivos da Etapa 1 (esquema 1, só o DRC) são migrados ao carregar.
Sem banco de dados: o processo vive na sessão do navegador e é salvo baixando o JSON.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path

from .modelo import _texto, nome_arquivo, normalizar, novo_drc
from .rascunho import RascunhoInvalido, de_json as drc_de_json

SCHEMA_PROCESSO = "processo-contratacao"
SCHEMA_VERSION_PROCESSO = 2
PASTA_DADOS = Path(__file__).resolve().parent / "dados"

ETAPAS = ["DFD", "Triagem", "Entrevista", "Ata", "DRC"]
ROTULOS_ETAPAS = {"DFD": "Importar DFD (Compras.gov.br)"}


def rotulo_etapa(etapa: str) -> str:
    return ROTULOS_ETAPAS.get(etapa, etapa)


def carregar_roteiro() -> dict:
    return json.loads((PASTA_DADOS / "roteiro_elicitacao.json").read_text(encoding="utf-8"))


ROTEIRO = carregar_roteiro()


def perguntas_entrevista(reduzido: bool = False, tipo: str = "") -> list[dict]:
    """Lista ordenada de perguntas. O bloco K é tratado como fechamento, não como pergunta.

    As perguntas adicionais do bloco D só entram quando o tipo ("Bem comum" ou
    "Serviço comum") é conhecido pela triagem.
    """
    saida = []
    for b in ROTEIRO["blocos"]:
        if b["bloco"] == "K":
            continue
        if reduzido and b["bloco"] not in ROTEIRO["blocos_reduzidos"]:
            continue
        for p in b["perguntas"]:
            saida.append({**p, "bloco": b["bloco"], "bloco_titulo": b["titulo"]})
        for p in b.get("perguntas_adicionais", []):
            if tipo and p.get("tipo") == tipo:
                saida.append({**p, "bloco": b["bloco"], "bloco_titulo": b["titulo"], "adicional": True})
    return saida


# ---------------------------------------------------------------------------
# DFD — art. 8º do Decreto nº 10.947/2022
# ---------------------------------------------------------------------------
PRIORIDADES_DFD = ["", "Baixa", "Média", "Alta"]
TIPOS_ITEM_DFD = ["", "Material", "Serviço"]

# (chave, inciso do art. 8º, rótulo, obrigatório)
CAMPOS_DFD = [
    ("justificativa", "I", "Justificativa da necessidade da contratação", True),
    ("descricao_objeto", "II", "Descrição sucinta do objeto", True),
    ("quantidade", "III", "Quantidade a ser contratada, considerada a expectativa de consumo anual", False),
    ("estimativa_valor", "IV", "Estimativa preliminar do valor da contratação", False),
    ("data_conclusao", "V", "Data pretendida para a conclusão da contratação", True),
    ("prioridade", "VI", "Grau de prioridade (baixa, média ou alta)", True),
    ("vinculacao", "VII", "Vinculação ou dependência com outro DFD", False),
    ("area_responsavel", "VIII", "Área requisitante ou técnica e responsável", True),
]

IDENTIFICACAO_DFD = [
    ("numero", "Número do DFD"),
    ("ano_pca", "Ano do PCA"),
    ("unidade", "Unidade / campus"),
    ("uasg", "UASG"),
    ("data", "Data do DFD"),
]

COLUNAS_ITENS_DFD = [
    ("tipo", "Material/Serviço"), ("codigo", "Código CATMAT/CATSER"), ("classe_pdm", "Grupo / Classe / PDM"),
    ("descricao", "Descrição"), ("unidade", "Unidade de fornecimento"), ("quantidade", "Quantidade"),
    ("valor_unitario", "Valor unitário (R$)"), ("valor_total", "Valor total (R$)"),
]

COLUNAS_RESPONSAVEIS_DFD = [("papel", "Despacho / papel"), ("nome", "Nome"), ("cargo", "Cargo/função"), ("area", "Área")]

# Campos trazidos do PDF do Compras.gov.br além dos anteriores, e registro da importação
CAMPOS_DFD_IMPORTADO = ["area_requisitante", "editado_por", "justificativa_prioridade", "acompanhamento",
                        "demandante", "responsavel_lancamento"]


def nova_importacao() -> dict:
    return {"arquivo_nome": "", "sha256": "", "tamanho_bytes": 0, "importado_em": "", "numero_dfd": "",
            "nao_encontrados": [], "paginas_ignoradas": 0, "pdf_base64": ""}
COLUNAS_PARTICIPANTES = [("papel", "Papel"), ("nome", "Nome"), ("cargo", "Cargo"), ("data", "Data")]


def _linhas(valor, colunas) -> list[dict]:
    saida = []
    if not isinstance(valor, list):
        return saida
    chaves = [c for c, _ in colunas]
    for linha in valor:
        if isinstance(linha, dict):
            nova = {c: _texto(linha.get(c, "")) for c in chaves}
            if any(nova.values()):
                saida.append(nova)
    return saida


def novo_dfd() -> dict:
    d = {c: "" for c, _ in IDENTIFICACAO_DFD}
    d.update({c: "" for c, _, _, _ in CAMPOS_DFD})
    d["data"] = date.today().strftime("%d/%m/%Y")
    d.update({c: "" for c in CAMPOS_DFD_IMPORTADO})
    d["itens"] = []
    d["responsaveis"] = []
    d["participantes"] = linhas_equipe_requisitante()
    d["importacao"] = nova_importacao()
    return d


PAPEL_EQUIPE_REQUISITANTE = "Equipe requisitante"


def linhas_equipe_requisitante(n: int = 2) -> list[dict]:
    """Linhas em branco do quadro de assinaturas, com o papel 'Equipe requisitante'."""
    return [{"papel": PAPEL_EQUIPE_REQUISITANTE, "nome": "", "cargo": "", "data": ""} for _ in range(n)]


def assinantes_equipe(participantes: list[dict]) -> list[dict]:
    """Assinantes do DFD e da ata: membros da equipe requisitante (nome, cargo e papel).

    Sem membros cadastrados, devolve linhas em branco com o papel 'Equipe requisitante'.
    """
    membros = [dict(p, papel=p.get("papel") or PAPEL_EQUIPE_REQUISITANTE)
               for p in participantes or [] if p.get("nome")]
    return membros or linhas_equipe_requisitante()


def normalizar_dfd(d: dict | None) -> dict:
    base = novo_dfd()
    d = d if isinstance(d, dict) else {}
    for c, _ in IDENTIFICACAO_DFD:
        if c in d:
            base[c] = _texto(d.get(c))
    for c, _, _, _ in CAMPOS_DFD:
        base[c] = _texto(d.get(c, ""))
    for c in CAMPOS_DFD_IMPORTADO:
        base[c] = _texto(d.get(c, ""))
    base["itens"] = _linhas(d.get("itens"), COLUNAS_ITENS_DFD)
    base["responsaveis"] = _linhas(d.get("responsaveis"), COLUNAS_RESPONSAVEIS_DFD)
    if "participantes" in d:
        base["participantes"] = _linhas(d.get("participantes"), COLUNAS_PARTICIPANTES)
    imp = d.get("importacao")
    if isinstance(imp, dict):
        novo = nova_importacao()
        for c in novo:
            if c in imp:
                novo[c] = imp[c]
        novo["nao_encontrados"] = [str(x) for x in (novo["nao_encontrados"] or [])] \
            if isinstance(novo["nao_encontrados"], list) else []
        try:
            novo["tamanho_bytes"] = int(novo["tamanho_bytes"] or 0)
            novo["paginas_ignoradas"] = int(novo["paginas_ignoradas"] or 0)
        except (TypeError, ValueError):
            novo["tamanho_bytes"], novo["paginas_ignoradas"] = 0, 0
        for c in ("arquivo_nome", "sha256", "importado_em", "numero_dfd", "pdf_base64"):
            novo[c] = _texto(novo[c])
        base["importacao"] = novo
    return base


def _num(v: str):
    v = (v or "").strip().replace("R$", "").replace(" ", "")
    if not v:
        return None
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def brl(v: float) -> str:
    return ("R$ " + f"{v:,.2f}").replace(",", "X").replace(".", ",").replace("X", ".")


def total_itens_dfd(dfd: dict) -> float | None:
    total, achou = 0.0, False
    for it in dfd.get("itens", []):
        q, vu = _num(it.get("quantidade", "")), _num(it.get("valor_unitario", ""))
        if q is not None and vu is not None:
            total += q * vu
            achou = True
    return total if achou else None


def _prob(codigo, gravidade, secao, mensagem, motivo):
    return {"codigo": codigo, "gravidade": gravidade, "secao": secao, "onde": secao,
            "mensagem": mensagem, "motivo": motivo}


def validar_dfd(dfd_bruto: dict) -> list[dict]:
    dfd = normalizar_dfd(dfd_bruto)
    probs = []
    importado = bool(dfd.get("importacao", {}).get("arquivo_nome"))
    for c, inciso, rotulo, obrig in CAMPOS_DFD:
        if obrig and not dfd[c] and c == "prioridade" and importado:
            probs.append(_prob("dfd_prioridade_ausente_pdf", "aviso", "Art. 8º, VI",
                               "Grau de prioridade não encontrado no PDF importado.",
                               "O PDF exportado do Compras.gov.br traz a justificativa da prioridade, mas pode não trazer o grau "
                               "(baixa, média ou alta). Informe o grau manualmente, se souber."))
            continue
        if obrig and not dfd[c]:
            probs.append(_prob("dfd_campo_obrigatorio", "critico", f"Art. 8º, {inciso}",
                               f"Campo vazio: {rotulo}.",
                               f"O inciso {inciso} do art. 8º do Decreto nº 10.947/2022 inclui essa informação no DFD."))
    if not dfd["quantidade"] and not any(i.get("quantidade") for i in dfd["itens"]):
        probs.append(_prob("dfd_sem_quantidade", "aviso", "Art. 8º, III",
                           "Quantidade não informada (nem no campo, nem nos itens).",
                           "A quantidade, considerada a expectativa de consumo anual, orienta o PCA e o ETP."))
    if not dfd["estimativa_valor"] and total_itens_dfd(dfd) is None:
        probs.append(_prob("dfd_sem_estimativa", "aviso", "Art. 8º, IV",
                           "Estimativa preliminar do valor não informada.",
                           "A estimativa preliminar é feita por procedimento simplificado (Decreto nº 10.947/2022, art. 8º, IV)."))
    if dfd["prioridade"] and dfd["prioridade"] not in PRIORIDADES_DFD[1:]:
        probs.append(_prob("dfd_prioridade_invalida", "aviso", "Art. 8º, VI",
                           f"Grau de prioridade não reconhecido: {dfd['prioridade']}.",
                           "Use baixa, média ou alta."))
    if dfd["data_conclusao"] and not re.fullmatch(r"\d{2}/\d{2}/\d{4}", dfd["data_conclusao"]):
        probs.append(_prob("dfd_data_formato", "aviso", "Art. 8º, V",
                           "Data pretendida fora do formato dd/mm/aaaa.",
                           "Datas no padrão brasileiro evitam ambiguidade."))
    if len(dfd["descricao_objeto"]) > 200:
        probs.append(_prob("dfd_objeto_longo", "aviso", "Art. 8º, II",
                           f"Descrição sucinta do objeto com {len(dfd['descricao_objeto'])} caracteres.",
                           "No DFD do Compras.gov.br, a descrição sucinta do objeto tem limite de 200 caracteres (Manual do DFD do IFMA)."))
    if not dfd["responsaveis"] and not dfd["area_responsavel"]:
        probs.append(_prob("dfd_sem_responsavel", "aviso", "Art. 8º, VIII",
                           "Nenhum responsável informado.", "O DFD identifica a área e o responsável."))
    textos = [dfd[c] for c, _ in IDENTIFICACAO_DFD] + [dfd[c] for c, _, _, _ in CAMPOS_DFD]
    textos += [v for t in ("itens", "responsaveis") for l in dfd[t] for v in l.values()]
    if any("[PREENCHER" in t.upper() for t in textos):
        probs.append(_prob("dfd_preencher", "critico", "DFD", "Marcador [PREENCHER] ainda presente no DFD.",
                           "Informação que faltava precisa ser obtida ou registrada como pendência."))
    return probs


# ---------------------------------------------------------------------------
# Triagem
# ---------------------------------------------------------------------------
def nova_triagem() -> dict:
    t = {q["id"]: {"resposta": "", "observacao": ""} for q in ROTEIRO["triagem"]}
    t["resultado_manual"] = ""
    t["justificativa"] = ""
    return t


def normalizar_triagem(t: dict | None) -> dict:
    base = nova_triagem()
    if isinstance(t, dict):
        for q in ROTEIRO["triagem"]:
            v = t.get(q["id"])
            if isinstance(v, dict):
                base[q["id"]] = {"resposta": _texto(v.get("resposta")), "observacao": _texto(v.get("observacao"))}
        base["resultado_manual"] = _texto(t.get("resultado_manual"))
        base["justificativa"] = _texto(t.get("justificativa"))
    return base


def resultado_triagem(t: dict) -> dict:
    """Sugere o encaminhamento conforme o roteiro (seção 2)."""
    t = normalizar_triagem(t)
    r = {q: t[q]["resposta"] for q in ("T1", "T2", "T3", "T4", "T5")}
    motivos, pendentes = [], []
    for q in ("T1", "T2", "T3", "T4", "T5"):
        if not r[q]:
            pendentes.append(q)
    resultado = "seguir"
    if r["T2"].startswith("Não"):
        resultado = "outro"
        motivos.append("Não é contratação comum: está fora do MVP; registrar e seguir o fluxo específico (obras, TIC, publicidade ou diálogo competitivo).")
    else:
        if r["T1"].startswith("Não, e não"):
            resultado = "ajustar"
            motivos.append("Demanda fora do PCA, sem justificativa e caminho de inclusão: resolver antes de elicitar.")
        elif r["T1"].startswith("Não, mas"):
            motivos.append("Demanda fora do PCA, com justificativa e caminho de inclusão registrados.")
        elif r["T1"] == "Não sei":
            resultado = "ajustar"
            motivos.append("Previsão no PCA não confirmada: verificar antes de elicitar.")
        if r["T4"] == "Não":
            resultado = "ajustar"
            motivos.append("Demandante não identificado ou sem conhecimento do problema: identificar quem deve ser ouvido.")
        if resultado == "seguir" and r["T3"].startswith("Sim"):
            resultado = "seguir_reduzido"
            motivos.append("Hipótese de ETP ou TR dispensado/facultado: aplicar o roteiro reduzido (blocos B, C, E e K).")
    if r["T5"] == "Sim":
        motivos.append("Há contratação anterior semelhante: trazer desempenho, quantitativos executados e problemas ocorridos (IN 58/2022, art. 10, III).")
    if pendentes:
        motivos.append("Itens da triagem ainda sem resposta: " + ", ".join(pendentes) + ".")
    return {"sugerido": resultado, "descricao": ROTEIRO["resultados_triagem"][resultado],
            "motivos": motivos, "pendentes": pendentes,
            "final": t["resultado_manual"] or resultado}


def roteiro_reduzido(proc: dict) -> bool:
    return resultado_triagem(proc.get("triagem", {}))["final"] == "seguir_reduzido"


# ---------------------------------------------------------------------------
# Entrevista
# ---------------------------------------------------------------------------
def nova_entrevista() -> dict:
    return {
        "data": "", "entrevistador": "", "demandante": "",
        "respostas": {},  # id -> {"resposta", "nao_sei", "observacao", "pulada", "motivo_pulo"}
        "sinais": [],     # [{"sinal", "pergunta", "observacao"}]
        "posicao": 0,
    }


def normalizar_entrevista(e: dict | None) -> dict:
    base = nova_entrevista()
    if not isinstance(e, dict):
        return base
    for c in ("data", "entrevistador", "demandante"):
        base[c] = _texto(e.get(c))
    resp = e.get("respostas")
    if isinstance(resp, dict):
        for k, v in resp.items():
            if isinstance(v, dict):
                base["respostas"][str(k)] = {
                    "resposta": _texto(v.get("resposta")),
                    "nao_sei": bool(v.get("nao_sei")),
                    "observacao": _texto(v.get("observacao")),
                    "pulada": bool(v.get("pulada")),
                    "motivo_pulo": _texto(v.get("motivo_pulo")),
                }
    sinais = e.get("sinais")
    if isinstance(sinais, list):
        for s in sinais:
            if isinstance(s, dict) and _texto(s.get("sinal")):
                base["sinais"].append({"sinal": _texto(s.get("sinal")), "pergunta": _texto(s.get("pergunta")),
                                       "observacao": _texto(s.get("observacao"))})
    _migrar_g5(base["respostas"])
    try:
        base["posicao"] = max(0, int(e.get("posicao", 0)))
    except (TypeError, ValueError):
        base["posicao"] = 0
    return base


NOTA_G5_ANTIGA = "Resposta dada à antiga pergunta G5 (antes do desdobramento em G5a–G5d, 15/12/2026)."


def _migrar_g5(respostas: dict) -> None:
    """Rascunhos salvos antes do desdobramento de G5 em G5a–G5d: a resposta antiga de G5 vai para G5a.

    Se G5a já tiver conteúdo próprio, a resposta antiga é acrescentada à observação de G5a.
    A chave G5 é mantida, para não perder nada do arquivo original.
    """
    antiga = respostas.get("G5")
    if not antiga:
        return
    tem_conteudo = bool(antiga["resposta"] or antiga["nao_sei"] or antiga["observacao"] or antiga["pulada"])
    if not tem_conteudo:
        return
    atual = respostas.get("G5a")
    if atual is None or not (atual["resposta"] or atual["nao_sei"] or atual["observacao"] or atual["pulada"]):
        novo = dict(antiga)
        novo["observacao"] = " ".join(x for x in (antiga["observacao"], NOTA_G5_ANTIGA) if x)
        respostas["G5a"] = novo
    elif NOTA_G5_ANTIGA not in atual["observacao"]:
        texto = antiga["resposta"] or ("não sei" if antiga["nao_sei"] else "") or antiga["observacao"]
        atual["observacao"] = " ".join(x for x in (atual["observacao"], NOTA_G5_ANTIGA, texto) if x)


def resposta(entrevista: dict, pid: str) -> dict:
    return entrevista.get("respostas", {}).get(pid) or {
        "resposta": "", "nao_sei": False, "observacao": "", "pulada": False, "motivo_pulo": ""}


def resposta_texto(entrevista: dict, pid: str) -> str:
    r = resposta(entrevista, pid)
    if r["nao_sei"]:
        return ""
    return r["resposta"]


def status_pergunta(entrevista: dict, pid: str) -> str:
    r = resposta(entrevista, pid)
    if r["pulada"]:
        return "pulada"
    if r["nao_sei"]:
        return "pendencia"
    if r["resposta"]:
        return "respondida"
    return "sem_resposta"


def progresso_entrevista(proc: dict) -> dict:
    e = normalizar_entrevista(proc.get("entrevista"))
    tipo = ""
    t2 = normalizar_triagem(proc.get("triagem"))["T2"]["resposta"]
    if t2 == "Sim, bem comum":
        tipo = "Bem comum"
    elif t2 == "Sim, serviço comum":
        tipo = "Serviço comum"
    perguntas = perguntas_entrevista(roteiro_reduzido(proc), tipo)
    cont = {"respondida": 0, "pendencia": 0, "pulada": 0, "sem_resposta": 0}
    for p in perguntas:
        cont[status_pergunta(e, p["id"])] += 1
    total = len(perguntas)
    feitas = total - cont["sem_resposta"]
    return {"total": total, "feitas": feitas, **cont, "perguntas": perguntas, "tipo": tipo}


def pendencias_entrevista(proc: dict) -> list[dict]:
    """Perguntas marcadas 'não sei / pendência' ou deixadas sem resposta viram pendências."""
    e = normalizar_entrevista(proc.get("entrevista"))
    saida = []
    for p in progresso_entrevista(proc)["perguntas"]:
        st = status_pergunta(e, p["id"])
        r = resposta(e, p["id"])
        if st == "pendencia":
            desc = f"Pergunta {p['id']} sem resposta do demandante: {p['pergunta']}"
        elif st == "sem_resposta":
            desc = f"Pergunta {p['id']} não respondida na entrevista: {p['pergunta']}"
        else:
            continue
        if r["observacao"]:
            desc += f" (observação: {r['observacao']})"
        saida.append({"id": "PEN-" + p["id"], "pendencia": desc, "critica": "não",
                      "responsavel": "", "prazo": "", "situacao": "aberta", "pergunta": p["id"]})
    return saida


# ---------------------------------------------------------------------------
# Ata de elicitação (modelo da seção 5.1 do roteiro)
# ---------------------------------------------------------------------------
SECOES_ATA = [
    ("problema", "Problema (bloco B)"),
    ("resultado", "Resultado esperado e aceitação (bloco C)"),
    ("requisitos", "Requisitos levantados (bloco D)"),
    ("quantitativo", "Quantitativo e memória de cálculo (bloco E)"),
    ("entrega", "Condições de entrega/execução (bloco F)"),
    ("alternativas", "Alternativas e mercado — visão do demandante (bloco G)"),
    ("restricoes", "Restrições (bloco H)"),
    ("riscos", "Riscos e providências (bloco I)"),
    ("gestao", "Gestão e fiscalização (bloco J)"),
]

MAPA_ATA = {
    "problema": ["B1", "B2", "B3", "B4", "B5", "B6", "B7"],
    "resultado": ["C1", "C2", "C3", "C4"],
    "requisitos": ["D1", "D2", "D3", "D4", "D5", "D6", "DB1", "DB2", "DB3", "DB4", "DS1", "DS2", "DS3", "DS4"],
    "quantitativo": ["E1", "E2", "E3", "E4", "E5", "E6"],
    "entrega": ["F1", "F2", "F3", "F4"],
    "alternativas": ["G1", "G2", "G3", "G4", "G5a", "G5b", "G5c", "G5d", "G6", "G7"],
    "restricoes": ["A3", "H1", "H2", "H3", "H4"],
    "riscos": ["I1", "I2", "I3", "I4", "I5"],
    "gestao": ["J1", "J2", "J3", "J4"],
}


def nova_ata() -> dict:
    a = {"objeto": "", "data": "", "demandante": "", "unidade": "", "entrevistador": "", "dfd_pca": ""}
    for c, _ in SECOES_ATA:
        a[c] = ""
    a["pendencias"] = ""
    a["sinais"] = ""
    a["validacao"] = ""
    a["participantes"] = linhas_equipe_requisitante()
    a["gerada_em"] = ""
    return a


def normalizar_ata(a: dict | None) -> dict:
    base = nova_ata()
    if not isinstance(a, dict):
        return base
    for c in list(base):
        if c == "participantes":
            continue
        if c in a:
            base[c] = _texto(a.get(c))
    if "participantes" in a:
        base["participantes"] = _linhas(a.get("participantes"), COLUNAS_PARTICIPANTES)
    return base


def _todas_perguntas_por_id() -> dict:
    idx = {}
    for b in ROTEIRO["blocos"]:
        for p in b["perguntas"] + b.get("perguntas_adicionais", []):
            idx[p["id"]] = p
    return idx


def gerar_ata(proc: dict) -> dict:
    """Monta a ata a partir do DFD e das respostas literais da entrevista."""
    dfd = normalizar_dfd(proc.get("dfd"))
    e = normalizar_entrevista(proc.get("entrevista"))
    idx = _todas_perguntas_por_id()
    ata = nova_ata()
    ata["objeto"] = dfd["descricao_objeto"] or normalizar(proc.get("drc") or novo_drc())["identificacao"]["nome"]
    ata["data"] = e["data"] or date.today().strftime("%d/%m/%Y")
    ata["demandante"] = e["demandante"]
    ata["unidade"] = dfd["area_responsavel"] or dfd["unidade"]
    ata["entrevistador"] = e["entrevistador"]
    ata["dfd_pca"] = " / ".join(x for x in (
        ("DFD " + dfd["numero"]) if dfd["numero"] else "",
        ("PCA " + dfd["ano_pca"]) if dfd["ano_pca"] else "") if x)
    for secao, ids in MAPA_ATA.items():
        linhas = []
        for pid in ids:
            if pid not in idx:
                continue
            st = status_pergunta(e, pid)
            r = resposta(e, pid)
            if st == "respondida":
                txt = r["resposta"]
            elif st == "pendencia":
                txt = "[PENDÊNCIA: o demandante não soube responder]"
            elif st == "pulada":
                txt = "[pulada" + (f": {r['motivo_pulo']}" if r["motivo_pulo"] else "") + "]"
            else:
                continue
            if r["observacao"] and st == "respondida":
                txt += f" (observação: {r['observacao']})"
            prefixo = f"{pid}: " if secao == "requisitos" else f"[{pid}] "
            linhas.append(prefixo + txt)
        ata[secao] = "\n".join(linhas)
    pend = pendencias_entrevista(proc)
    ata["pendencias"] = "\n".join(f"{p['id']} — {p['pendencia']}" for p in pend) or "Nenhuma pendência registrada."
    ata["sinais"] = "\n".join(
        f"{s['sinal']}" + (f" (pergunta {s['pergunta']})" if s["pergunta"] else "") + (f": {s['observacao']}" if s["observacao"] else "")
        for s in e["sinais"])
    # A ata é assinada pela equipe requisitante: mantém os membros já cadastrados na ata;
    # senão, usa os membros cadastrados no DFD; senão, linhas em branco.
    antigos = [p for p in normalizar_ata(proc.get("ata"))["participantes"] if p.get("nome")]
    do_dfd = [p for p in dfd["participantes"] if p.get("nome")]
    if antigos:
        ata["participantes"] = antigos
    elif do_dfd:
        ata["participantes"] = [dict(p) for p in do_dfd]
    else:
        ata["participantes"] = linhas_equipe_requisitante()
    ata["gerada_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    return ata


def validar_ata(proc: dict) -> list[dict]:
    ata = normalizar_ata(proc.get("ata"))
    probs = []
    for c, rotulo in (("objeto", "Objeto/necessidade resumida"), ("data", "Data"), ("demandante", "Demandante")):
        if not ata[c]:
            probs.append(_prob("ata_campo", "critico", "Identificação da ata", f"Campo vazio: {rotulo}.",
                               "A ata identifica a entrevista, o demandante e a data."))
    if not ata["problema"]:
        probs.append(_prob("ata_sem_problema", "critico", "Problema (bloco B)", "Problema não registrado na ata.",
                           "O problema é o ponto de partida do método e do ETP."))
    for c, rotulo in SECOES_ATA[1:]:
        if not ata[c]:
            probs.append(_prob("ata_secao_vazia", "aviso", rotulo, f"Seção vazia: {rotulo}.",
                               "Confira se o bloco foi pulado com justificativa."))
    if not ata["validacao"]:
        probs.append(_prob("ata_sem_validacao", "aviso", "Validação", "Validação do demandante não registrada.",
                           "Sem validação, a elicitação não está concluída (bloco K do roteiro)."))
    if not any(p.get("nome") for p in ata["participantes"]):
        probs.append(_prob("ata_sem_assinantes", "aviso", "Assinaturas", "Nenhum participante com nome para assinatura.",
                           "O PDF para assinatura precisa identificar quem assina."))
    return probs


# ---------------------------------------------------------------------------
# Processo
# ---------------------------------------------------------------------------
def novo_processo() -> dict:
    return {
        "schema": SCHEMA_PROCESSO,
        "schema_version": SCHEMA_VERSION_PROCESSO,
        "dfd": novo_dfd(),
        "triagem": nova_triagem(),
        "entrevista": nova_entrevista(),
        "ata": nova_ata(),
        "drc": novo_drc(),
        "drc_instantaneo": {},   # último conteúdo aplicado automaticamente ao DRC (para não sobrescrever edições)
        "origem": "novo",
    }


def normalizar_processo(p: dict) -> dict:
    base = novo_processo()
    base["dfd"] = normalizar_dfd(p.get("dfd"))
    base["triagem"] = normalizar_triagem(p.get("triagem"))
    base["entrevista"] = normalizar_entrevista(p.get("entrevista"))
    base["ata"] = normalizar_ata(p.get("ata"))
    base["drc"] = normalizar(p.get("drc") if isinstance(p.get("drc"), dict) else {})
    inst = p.get("drc_instantaneo")
    base["drc_instantaneo"] = inst if isinstance(inst, dict) else {}
    base["origem"] = _texto(p.get("origem")) or "novo"
    return base


def processo_para_json(proc: dict) -> str:
    p = normalizar_processo(proc)
    env = {
        "schema": SCHEMA_PROCESSO,
        "schema_version": SCHEMA_VERSION_PROCESSO,
        "salvo_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        "dfd": p["dfd"], "triagem": p["triagem"], "entrevista": p["entrevista"],
        "ata": p["ata"], "drc": {k: v for k, v in p["drc"].items() if k not in ("schema", "schema_version")},
        "drc_instantaneo": p["drc_instantaneo"],
    }
    return json.dumps(env, ensure_ascii=False, indent=2)


def processo_de_json(conteudo: str | bytes) -> tuple[dict, str]:
    """Lê um JSON do processo (esquema 2) ou um rascunho da Etapa 1 (esquema 1).

    Retorna (processo, mensagem)."""
    if isinstance(conteudo, bytes):
        try:
            conteudo = conteudo.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RascunhoInvalido("O arquivo não está em UTF-8.") from exc
    try:
        dados = json.loads(conteudo)
    except json.JSONDecodeError as exc:
        raise RascunhoInvalido(f"JSON inválido: {exc.msg} (linha {exc.lineno}).") from exc
    if not isinstance(dados, dict):
        raise RascunhoInvalido("O arquivo não contém um objeto JSON.")

    if dados.get("schema") == SCHEMA_PROCESSO:
        versao = dados.get("schema_version")
        if not isinstance(versao, int):
            raise RascunhoInvalido("Versão do esquema ausente ou inválida.")
        if versao > SCHEMA_VERSION_PROCESSO:
            raise RascunhoInvalido(
                f"O arquivo usa a versão {versao} do esquema, mais nova que a suportada por este app "
                f"(versão {SCHEMA_VERSION_PROCESSO}). Atualize o app.")
        p = normalizar_processo(dados)
        p["origem"] = "esquema 2"
        return p, "Processo carregado (esquema 2)."

    # Etapa 1: rascunho só com o DRC
    drc = drc_de_json(conteudo)
    p = novo_processo()
    p["drc"] = drc
    p["origem"] = "migrado do esquema 1"
    return p, "Rascunho da Etapa 1 (esquema 1) carregado e migrado para o esquema 2. DFD, triagem, entrevista e ata ficaram em branco."


def hash_conteudo_processo(proc: dict, tamanho: int = 10) -> str:
    """Hash do processo sem o horário em que foi salvo (estável entre atualizações da tela)."""
    env = json.loads(processo_para_json(proc))
    env.pop("salvo_em", None)
    return hash_processo(env, tamanho)


def hash_processo(obj: dict, tamanho: int = 10) -> str:
    txt = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()[:tamanho]


def nome_arquivo_processo(proc: dict) -> str:
    p = normalizar_processo(proc)
    nome = p["drc"]["identificacao"]["nome"] or p["dfd"]["descricao_objeto"] or "sem-nome"
    return nome_arquivo({"identificacao": {"nome": nome}}, "").replace("drc-", "processo-", 1) + ".json"


def nome_arquivo_doc(proc: dict, prefixo: str, sufixo: str) -> str:
    p = normalizar_processo(proc)
    nome = {"dfd": p["dfd"]["descricao_objeto"], "ata": p["ata"]["objeto"]}.get(prefixo, "") or \
        p["drc"]["identificacao"]["nome"] or "sem-nome"
    return nome_arquivo({"identificacao": {"nome": nome}}, "").replace("drc-", prefixo + "-", 1) + sufixo
