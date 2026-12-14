"""Salvar e carregar rascunhos do DRC em JSON (sem banco de dados)."""
from __future__ import annotations

import json
from datetime import datetime

from .modelo import SCHEMA, SCHEMA_VERSION, TABELAS, SECOES_ESCALARES, normalizar


class RascunhoInvalido(ValueError):
    """Arquivo que não é um rascunho de DRC válido."""


def para_json(drc: dict) -> str:
    dados = normalizar(drc)
    envelope = {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "salvo_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        "drc": {k: v for k, v in dados.items() if k not in ("schema", "schema_version")},
    }
    return json.dumps(envelope, ensure_ascii=False, indent=2)


def de_json(conteudo: str | bytes) -> dict:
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

    if "drc" in dados:
        if dados.get("schema") != SCHEMA:
            raise RascunhoInvalido("Este arquivo não é um rascunho de DRC.")
        versao = dados.get("schema_version")
        corpo = dados["drc"]
    else:
        # formato antigo/simples: o próprio DRC na raiz
        versao = dados.get("schema_version", 1)
        corpo = dados
    if not isinstance(versao, int):
        raise RascunhoInvalido("Versão do esquema ausente ou inválida.")
    if versao > SCHEMA_VERSION:
        raise RascunhoInvalido(
            f"O arquivo usa a versão {versao} do esquema, mais nova que a suportada por este app "
            f"(versão {SCHEMA_VERSION}). Atualize o app.")
    if not isinstance(corpo, dict):
        raise RascunhoInvalido("O conteúdo do DRC não é um objeto JSON.")
    conhecidas = {s for s, _, _ in SECOES_ESCALARES} | set(TABELAS)
    if not conhecidas & set(corpo):
        raise RascunhoInvalido("Este arquivo não parece um rascunho de DRC (nenhuma seção reconhecida).")
    for t in TABELAS:
        if t in corpo and not isinstance(corpo[t], list):
            raise RascunhoInvalido(f"A tabela '{t}' deveria ser uma lista.")
    return normalizar(corpo)
