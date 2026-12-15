"""Regras de validação do DRC (gate da fase 2 do método).

Cada problema encontrado vira um dicionário:
    {"codigo", "gravidade" ("critico" | "aviso"), "secao", "onde", "mensagem", "motivo"}

Enquanto houver problema crítico, o PDF "versão para assinatura" fica bloqueado;
o PDF "RASCUNHO" continua disponível.
"""
from __future__ import annotations

from .modelo import MARCADOR_PENDENTE, SECOES_ESCALARES, TABELAS, normalizar

CRITICO = "critico"
AVISO = "aviso"


def _p(codigo, gravidade, secao, onde, mensagem, motivo):
    return {"codigo": codigo, "gravidade": gravidade, "secao": secao, "onde": onde,
            "mensagem": mensagem, "motivo": motivo}


def _rotulo_linha(tabela: str, i: int, linha: dict) -> str:
    ident = linha.get("id") or ""
    if tabela == "itens":
        ident = linha.get("item", "")
    if tabela == "pendencias":
        ident = linha.get("id", "")
    return f"linha {i + 1}" + (f" ({ident})" if ident else "")


def _sim(v: str) -> bool:
    return v.strip().lower() in {"sim", "s", "crítica", "critica", "true", "x"}


def _resolvida(v: str) -> bool:
    return v.strip().lower().startswith("resolvid")


def _percorrer_textos(drc: dict):
    for secao, titulo, campos in SECOES_ESCALARES:
        for c, rotulo, _ in campos:
            yield titulo, rotulo, drc[secao].get(c, "")
    for tabela, (titulo, colunas) in TABELAS.items():
        for i, linha in enumerate(drc.get(tabela, [])):
            for c, rotulo in colunas:
                yield titulo, f"{_rotulo_linha(tabela, i, linha)}, {rotulo}", linha.get(c, "")


def validar(drc_bruto: dict) -> list[dict]:
    drc = normalizar(drc_bruto)
    problemas: list[dict] = []

    # 1. Campos obrigatórios vazios
    for secao, titulo, campos in SECOES_ESCALARES:
        for c, rotulo, obrig in campos:
            if obrig and not drc[secao].get(c):
                problemas.append(_p(
                    "campo_obrigatorio", CRITICO, titulo, rotulo,
                    f"Campo obrigatório vazio: {rotulo}.",
                    "Sem essa informação o DRC não identifica a contratação ou não descreve o problema a resolver."))

    if not drc["resultados"]:
        problemas.append(_p(
            "sem_resultados", CRITICO, "2. Resultado esperado e critérios de aceitação", "tabela",
            "Nenhum resultado esperado cadastrado.",
            "O demandante precisa dizer como se saberá que a contratação deu certo (critérios de aceitação)."))

    requisitos = drc["requisitos_funcionais"] + drc["requisitos_nao_funcionais"]
    if not requisitos:
        problemas.append(_p(
            "sem_requisitos", CRITICO, "3. Requisitos", "tabelas 3.1 e 3.2",
            "Nenhum requisito funcional ou não funcional cadastrado.",
            "O DRC é a especificação dos requisitos; sem requisitos não há o que validar."))

    if not drc["itens"]:
        problemas.append(_p(
            "sem_itens", CRITICO, "4. Quantitativos e memória de cálculo", "tabela de itens",
            "Nenhum item/quantitativo cadastrado.",
            "A estimativa de quantidades é elemento obrigatório do ETP (Lei 14.133/2021, art. 18, § 1º, IV)."))

    participantes_nomeados = [p for p in drc["participantes"] if p.get("nome")]
    if not participantes_nomeados:
        problemas.append(_p(
            "sem_participantes", CRITICO, "12. Validação e histórico de versões", "participantes",
            "Nenhum participante com nome para o quadro de assinaturas.",
            "O PDF para assinatura precisa identificar quem assina."))
    elif not any(p.get("papel", "").strip().lower() == "demandante" for p in participantes_nomeados):
        problemas.append(_p(
            "sem_demandante", CRITICO, "12. Validação e histórico de versões", "participantes",
            "O demandante não está identificado entre os participantes.",
            "O DRC só é validado com a confirmação do demandante."))

    # 2. Requisito essencial sem critério de aceitação
    for tabela in ("requisitos_funcionais", "requisitos_nao_funcionais"):
        titulo = TABELAS[tabela][0]
        for i, req in enumerate(drc[tabela]):
            if req.get("status", "").strip().lower() == "removido":
                continue
            onde = _rotulo_linha(tabela, i, req)
            if not req.get("descricao"):
                problemas.append(_p(
                    "requisito_sem_descricao", CRITICO, titulo, onde,
                    f"Requisito sem descrição ({onde}).",
                    "Um requisito precisa dizer, de forma verificável, o que a solução deve entregar."))
            prio = req.get("prioridade", "").strip().lower()
            if not prio:
                problemas.append(_p(
                    "requisito_sem_prioridade", AVISO, titulo, onde,
                    f"Requisito sem prioridade ({onde}).",
                    "Classifique como essencial, importante ou desejável, junto com o demandante."))
            if prio == "essencial" and not req.get("criterio_aceitacao"):
                problemas.append(_p(
                    "essencial_sem_criterio", CRITICO, titulo, onde,
                    f"Requisito essencial sem critério de aceitação ({onde}).",
                    "Requisito que não pode ser verificado objetivamente é desejo, não requisito; sem critério, a fiscalização não consegue medir o cumprimento."))
            elif prio in ("importante", "desejável", "desejavel") and not req.get("criterio_aceitacao"):
                problemas.append(_p(
                    "requisito_sem_criterio", AVISO, titulo, onde,
                    f"Requisito {prio} sem critério de aceitação ({onde}).",
                    "Todo requisito relevante deve ter critério de aceitação."))
            if not req.get("origem"):
                problemas.append(_p(
                    "requisito_sem_origem", AVISO, titulo, onde,
                    f"Requisito sem origem registrada ({onde}).",
                    "A origem (pergunta da elicitação, norma ou lição aprendida) garante a rastreabilidade."))

    # IDs de requisitos repetidos
    ids = [r.get("id", "").strip().upper() for r in requisitos + drc["requisitos_conformidade"] if r.get("id")]
    repetidos = sorted({x for x in ids if ids.count(x) > 1})
    for x in repetidos:
        problemas.append(_p(
            "id_repetido", AVISO, "3. Requisitos", x,
            f"ID de requisito repetido: {x}.",
            "IDs repetidos quebram a matriz de rastreabilidade."))

    # 3. Item sem memória de cálculo
    for i, item in enumerate(drc["itens"]):
        onde = _rotulo_linha("itens", i, item)
        if not item.get("memoria"):
            problemas.append(_p(
                "item_sem_memoria", CRITICO, "4. Quantitativos e memória de cálculo", onde,
                f"Item sem memória de cálculo ({onde}).",
                "Quantidade sem memória é pendência: a Lei 14.133/2021, art. 18, § 1º, IV, exige as memórias de cálculo e os documentos que lhes dão suporte."))
        if not item.get("quantidade"):
            problemas.append(_p(
                "item_sem_quantidade", CRITICO, "4. Quantitativos e memória de cálculo", onde,
                f"Item sem quantidade ({onde}).",
                "Sem quantidade não há como estimar valor nem julgar propostas."))
        if not item.get("unidade"):
            problemas.append(_p(
                "item_sem_unidade", AVISO, "4. Quantitativos e memória de cálculo", onde,
                f"Item sem unidade de medida ({onde}).",
                "A unidade evita ambiguidade na quantidade."))

    # 4. Pendência crítica aberta
    for i, pen in enumerate(drc["pendencias"]):
        if _sim(pen.get("critica", "")) and not _resolvida(pen.get("situacao", "")):
            onde = _rotulo_linha("pendencias", i, pen)
            desc = pen.get("pendencia") or "sem descrição"
            problemas.append(_p(
                "pendencia_critica_aberta", CRITICO, "11. Pendências", onde,
                f"Pendência crítica aberta ({onde}): {desc}.",
                "Pendência crítica aberta impede a validação do DRC (gate da fase 2)."))

    # 5. [PREENCHER] remanescente
    for secao, onde, texto in _percorrer_textos(drc):
        if MARCADOR_PENDENTE in (texto or "").upper():
            problemas.append(_p(
                "preencher_remanescente", CRITICO, secao, onde,
                f"Marcador [PREENCHER] ainda presente em {secao} — {onde}.",
                "O marcador indica informação que faltava; ela precisa ser obtida ou virar pendência registrada, nunca ficar no documento assinado."))

    # Avisos adicionais
    if not drc["rastreabilidade"]:
        problemas.append(_p(
            "sem_rastreabilidade", AVISO, "10. Matriz de rastreabilidade", "tabela",
            "Matriz de rastreabilidade vazia.",
            "A matriz liga necessidade → requisito → ETP → TR → fiscalização."))
    essenciais = [r for r in requisitos if r.get("prioridade", "").lower() == "essencial"
                  and r.get("status", "").lower() != "removido"]
    rastreados = " ".join(l.get("requisito", "") for l in drc["rastreabilidade"]).upper()
    for r in essenciais:
        rid = r.get("id", "").strip().upper()
        if drc["rastreabilidade"] and rid and rid not in rastreados:
            problemas.append(_p(
                "essencial_sem_rastreio", AVISO, "10. Matriz de rastreabilidade", rid,
                f"Requisito essencial {rid} não aparece na matriz de rastreabilidade.",
                "Requisito essencial sem rastreio até a fiscalização é promessa sem verificação."))

    return problemas


def criticos(problemas: list[dict]) -> list[dict]:
    return [p for p in problemas if p["gravidade"] == CRITICO]


def avisos(problemas: list[dict]) -> list[dict]:
    return [p for p in problemas if p["gravidade"] == AVISO]


def pode_gerar_assinatura(problemas: list[dict]) -> bool:
    return not criticos(problemas)
