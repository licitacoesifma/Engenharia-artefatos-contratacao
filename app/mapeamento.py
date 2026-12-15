"""Pré-preenchimento do DRC a partir do DFD, da triagem, da entrevista e da ata.

O mapeamento fica em app/dados/mapeamento_drc.json. A geração não sobrescreve o que o
usuário editou, a não ser que ele confirme.
"""
from __future__ import annotations

import copy
import json

from .modelo import TABELAS, linha_vazia, normalizar
from .processo import (
    PASTA_DADOS, normalizar_ata, normalizar_dfd, normalizar_entrevista, normalizar_processo,
    normalizar_triagem, pendencias_entrevista, resposta_texto,
)

MAPEAMENTO = json.loads((PASTA_DADOS / "mapeamento_drc.json").read_text(encoding="utf-8"))


def _fonte(proc: dict, f) -> str:
    """Resolve uma fonte do mapeamento. Devolve '' se não houver conteúdo."""
    if isinstance(f, str):
        return f
    if "resposta" in f:
        v = resposta_texto(normalizar_entrevista(proc.get("entrevista")), f["resposta"])
    elif "dfd" in f:
        v = normalizar_dfd(proc.get("dfd")).get(f["dfd"], "")
    elif f.get("origem") == "dfd":
        v = normalizar_dfd(proc.get("dfd")).get(f["campo"], "")
    elif f.get("origem") == "ata":
        v = normalizar_ata(proc.get("ata")).get(f["campo"], "")
    elif f.get("origem") == "entrevista":
        v = normalizar_entrevista(proc.get("entrevista")).get(f["campo"], "")
    elif f.get("origem") == "resposta":
        v = resposta_texto(normalizar_entrevista(proc.get("entrevista")), f["pergunta"])
    elif f.get("origem") == "dfd_responsavel":
        dfd = normalizar_dfd(proc.get("dfd"))
        r = dfd["responsaveis"][0] if dfd["responsaveis"] else None
        v = " — ".join(x for x in (r.get("nome", ""), r.get("cargo", "")) if x) if r else ""
    elif f.get("origem") == "triagem_tipo":
        t2 = normalizar_triagem(proc.get("triagem"))["T2"]["resposta"]
        v = {"Sim, bem comum": "Bem comum", "Sim, serviço comum": "Serviço comum"}.get(t2, "")
    elif f.get("origem") == "ata_referencia":
        ata = normalizar_ata(proc.get("ata"))
        v = ""
        if ata["data"] or ata["objeto"]:
            v = "Ata de elicitação" + (f" de {ata['data']}" if ata["data"] else "") + (f" — {ata['objeto']}" if ata["objeto"] else "")
    elif "juntar" in f:
        partes = [_fonte(proc, x) for x in f["juntar"]]
        return f.get("separador", " ").join(p for p in partes if p)
    elif "primeiro" in f:
        for x in f["primeiro"]:
            v = _fonte(proc, x)
            if v:
                return v
        return ""
    else:
        v = ""
    if not v:
        return ""
    if "texto" in f:
        return f["texto"]
    return f.get("prefixo", "") + v


def _linha_completa(tabela: str, valores: dict) -> dict:
    linha = linha_vazia(tabela)
    linha.update(valores)
    return linha


def gerar_conteudo_drc(proc: dict) -> dict:
    """Calcula o conteúdo que o mapeamento produz: {"campos": {destino: valor}, "tabelas": {tabela: [linhas]}, "pendencias": [...]}"""
    proc = normalizar_processo(proc)
    campos = {}
    for regra in MAPEAMENTO["campos"]:
        partes = [_fonte(proc, f) for f in regra["fontes"]]
        partes = [p for p in partes if p]
        if not partes:
            continue
        campos[regra["destino"]] = partes[0] if regra.get("modo", "primeiro") == "primeiro" else regra.get("separador", " ").join(partes)

    dfd = proc["dfd"]
    tabelas: dict[str, list[dict]] = {}
    for regra in MAPEAMENTO["tabelas"]:
        destino = regra["destino"]
        linhas = []
        if regra.get("de_ata_participantes"):
            # A ata é assinada pela equipe requisitante; no DRC, o membro que é o demandante
            # entrevistado aparece com o papel "Demandante", que a validação do DRC exige.
            demandante = (proc["ata"].get("demandante") or proc["entrevista"].get("demandante") or "").strip().lower()
            for p in proc["ata"]["participantes"]:
                if not p.get("nome"):
                    continue
                linha = dict(p)
                if demandante and p["nome"].strip().lower() == demandante:
                    linha["papel"] = "Demandante"
                linhas.append(_linha_completa(destino, linha))
            tabelas[destino] = linhas
            continue
        for spec in regra.get("linhas", []):
            if spec.get("de_dfd_itens"):
                for it in dfd["itens"]:
                    if not (it.get("descricao") or it.get("classe_pdm")):
                        continue
                    it = dict(it, descricao=it.get("descricao") or it.get("classe_pdm"))
                    qtd = " ".join(x for x in (it.get("quantidade", ""),) if x)
                    linhas.append(_linha_completa(destino, {
                        "item": it["descricao"] + (f" (CATMAT/CATSER {it['codigo']})" if it.get("codigo") else ""),
                        "unidade": it.get("unidade", ""), "quantidade": qtd,
                        "memoria": _fonte(proc, spec.get("memoria_fonte", "")),
                    }))
                continue
            if spec.get("somente_sem_dfd_itens") and any(i.get("descricao") for i in dfd["itens"]):
                continue
            if spec.get("quando") and not all(resposta_texto(proc["entrevista"], q) for q in spec["quando"]):
                continue
            valores = {c: _fonte(proc, v) for c, v in spec["valores"].items()}
            conteudo = [v for c, v in valores.items() if c not in ("id", "status", "restricao") and v]
            if not conteudo:
                continue
            linhas.append(_linha_completa(destino, valores))
        tabelas[destino] = linhas

    pend = [{k: v for k, v in p.items() if k != "pergunta"} for p in pendencias_entrevista(proc)]
    return {"campos": campos, "tabelas": tabelas, "pendencias": pend}


def _get(drc: dict, caminho: str) -> str:
    s, c = caminho.split(".", 1)
    return drc.get(s, {}).get(c, "")


def _set(drc: dict, caminho: str, valor: str):
    s, c = caminho.split(".", 1)
    drc.setdefault(s, {})[c] = valor


def _rotulo_campo(destino: str) -> str:
    for r in MAPEAMENTO["campos"]:
        if r["destino"] == destino:
            return r["rotulo"]
    return destino


def _rotulo_tabela(destino: str) -> str:
    for r in MAPEAMENTO["tabelas"]:
        if r["destino"] == destino:
            return r["rotulo"]
    return TABELAS.get(destino, (destino,))[0]


def _chave_linha(linha: dict) -> str:
    return json.dumps(linha, ensure_ascii=False, sort_keys=True)


def _norm_linhas(tabela: str, linhas: list[dict]) -> list[dict]:
    saida = []
    for l in linhas or []:
        nova = linha_vazia(tabela)
        nova.update({k: ("" if v is None else str(v).strip()) for k, v in l.items() if k in nova})
        saida.append(nova)
    return saida


def _eh_restricao_padrao_vazia(linha: dict) -> bool:
    return not linha.get("valor") and not linha.get("fonte")


def planejar_drc(proc: dict) -> dict:
    """Compara o DRC atual com o conteúdo gerado e lista conflitos (edições do usuário)."""
    proc = normalizar_processo(proc)
    drc = proc["drc"]
    gerado = gerar_conteudo_drc(proc)
    inst = proc.get("drc_instantaneo") or {}
    inst_campos = inst.get("campos", {})
    inst_tab = inst.get("tabelas", {})
    conflitos = []

    for destino, novo in gerado["campos"].items():
        atual = _get(drc, destino)
        if not atual or atual == novo or atual == inst_campos.get(destino):
            continue
        conflitos.append({"tipo": "campo", "destino": destino, "rotulo": _rotulo_campo(destino),
                          "atual": atual, "novo": novo})

    for tabela, novas in gerado["tabelas"].items():
        if tabela not in inst_tab:
            continue  # primeira geração: nada foi gerado antes, nada a proteger além das linhas manuais
        antes = inst_tab.get(tabela, [])
        atual = _norm_linhas(tabela, drc.get(tabela, []))
        atuais_chaves = [_chave_linha(l) for l in atual]
        antes_chaves = [_chave_linha(l) for l in antes]
        editadas = [l for l in antes if _chave_linha(l) not in atuais_chaves]
        novas_chaves = [_chave_linha(l) for l in novas]
        mudou = sorted(antes_chaves) != sorted(novas_chaves)
        if editadas and mudou:
            conflitos.append({"tipo": "tabela", "destino": tabela, "rotulo": _rotulo_tabela(tabela),
                              "atual": f"{len(editadas)} linha(s) gerada(s) anteriormente foram editadas ou removidas",
                              "novo": f"{len(novas)} linha(s) gerada(s) pela entrevista"})

    # pendências geradas anteriormente e editadas pelo usuário
    antes_pend = inst.get("pendencias", [])
    atual_pend = _norm_linhas("pendencias", drc.get("pendencias", []))
    atuais_ids = {l.get("id"): l for l in atual_pend}
    for l in antes_pend:
        a = atuais_ids.get(l.get("id"))
        if a is None or _chave_linha(a) != _chave_linha(l):
            nova = next((p for p in gerado["pendencias"] if p["id"] == l.get("id")), None)
            if nova is None or a is None or _chave_linha(nova) != _chave_linha(a):
                conflitos.append({"tipo": "pendencia", "destino": l.get("id"), "rotulo": f"11. Pendência {l.get('id')}",
                                  "atual": "editada ou removida pelo usuário", "novo": "atualizada pela entrevista"})
    return {"gerado": gerado, "conflitos": conflitos}


def aplicar_drc(proc: dict, sobrescrever: bool = False) -> tuple[dict, dict]:
    """Aplica o conteúdo gerado ao DRC do processo.

    Se houver edições do usuário em conflito e sobrescrever=False, nada é alterado e o
    relatório traz os conflitos. Retorna (processo, relatorio).
    """
    proc = normalizar_processo(proc)
    plano = planejar_drc(proc)
    conflitos = plano["conflitos"]
    if conflitos and not sobrescrever:
        return proc, {"aplicado": False, "conflitos": conflitos, "alteracoes": []}

    drc = copy.deepcopy(proc["drc"])
    gerado = plano["gerado"]
    inst = proc.get("drc_instantaneo") or {}
    inst_campos = dict(inst.get("campos", {}))
    inst_tab = dict(inst.get("tabelas", {}))
    alteracoes = []
    conflitos_dest = {c["destino"] for c in conflitos}

    for destino, novo in gerado["campos"].items():
        atual = _get(drc, destino)
        if destino in conflitos_dest and not sobrescrever:
            continue
        if atual != novo:
            _set(drc, destino, novo)
            alteracoes.append(_rotulo_campo(destino))
        inst_campos[destino] = novo

    for tabela, novas in gerado["tabelas"].items():
        if tabela in conflitos_dest and not sobrescrever:
            continue
        atual = _norm_linhas(tabela, drc.get(tabela, []))
        antes_chaves = {_chave_linha(l) for l in inst_tab.get(tabela, [])}
        primeira = tabela not in inst_tab
        if tabela == "restricoes":
            manuais = [l for l in atual if _chave_linha(l) not in antes_chaves and not _eh_restricao_padrao_vazia(l)]
        elif tabela == "participantes":
            manuais = [l for l in atual if _chave_linha(l) not in antes_chaves and l.get("nome")]
        else:
            manuais = [l for l in atual if _chave_linha(l) not in antes_chaves and any(v for v in l.values())]
        if primeira:
            # mantém o que já existe e acrescenta o gerado que ainda não está lá
            existentes = {_chave_linha(l) for l in manuais}
            resultado = manuais + [l for l in novas if _chave_linha(l) not in existentes]
        else:
            resultado = novas + manuais
        if resultado != atual:
            alteracoes.append(_rotulo_tabela(tabela))
        drc[tabela] = resultado
        inst_tab[tabela] = novas

    # pendências da entrevista
    atual_pend = _norm_linhas("pendencias", drc.get("pendencias", []))
    antes_pend = {l.get("id"): l for l in inst.get("pendencias", [])}
    geradas = {p["id"]: _linha_completa("pendencias", p) for p in gerado["pendencias"]}
    pend_conflito = {c["destino"] for c in conflitos if c["tipo"] == "pendencia"}
    novas_pend = []
    vistos = set()
    for l in atual_pend:
        pid = l.get("id")
        if pid in antes_pend or pid in geradas:
            if pid in pend_conflito and not sobrescrever:
                novas_pend.append(l)
                vistos.add(pid)
                continue
            if pid in geradas:
                novas_pend.append(geradas[pid])
                vistos.add(pid)
            # gerada antes e resolvida agora: sai
            continue
        novas_pend.append(l)
    for pid, p in geradas.items():
        if pid not in vistos:
            novas_pend.append(p)
    if novas_pend != atual_pend:
        alteracoes.append("11. Pendências")
    drc["pendencias"] = novas_pend

    novo_inst = {"campos": inst_campos, "tabelas": inst_tab, "pendencias": list(geradas.values())}
    if not sobrescrever and pend_conflito:
        novo_inst["pendencias"] = [l for l in inst.get("pendencias", []) if l.get("id") in pend_conflito] + \
            [l for l in geradas.values() if l.get("id") not in pend_conflito]
    proc["drc"] = normalizar(drc)
    # guarda o instantâneo com as linhas como ficaram no DRC (normalizadas)
    novo_inst["tabelas"] = {t: [l for l in proc["drc"].get(t, []) if _chave_linha(l) in {_chave_linha(x) for x in ls}]
                            for t, ls in novo_inst["tabelas"].items()}
    proc["drc_instantaneo"] = novo_inst
    return proc, {"aplicado": True, "conflitos": conflitos, "alteracoes": alteracoes, "sobrescreveu": bool(conflitos)}
