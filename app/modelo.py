"""Modelo de dados do Documento de Requisitos da Contratação (DRC).

O DRC é guardado como um dicionário simples (serializável em JSON). As tabelas
são listas de dicionários, uma por linha. Este módulo não depende do Streamlit.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from datetime import date

SCHEMA = "drc"
SCHEMA_VERSION = 1
MARCADOR_PENDENTE = "[PREENCHER"

TIPOS_CONTRATACAO = ["", "Bem comum", "Serviço comum"]
PRIORIDADES = ["", "essencial", "importante", "desejável"]
STATUS_REQUISITO = ["proposto", "validado", "alterado", "removido"]
NIVEIS = ["", "baixa", "média", "alta"]
IMPACTOS = ["", "baixo", "médio", "alto"]
SIM_NAO = ["não", "sim"]
SITUACOES_PENDENCIA = ["aberta", "resolvida"]
PAPEIS_PARTICIPANTE = [
    "",
    "Demandante",
    "Área técnica",
    "Equipe de planejamento",
    "Integrante requisitante",
    "Integrante administrativo",
    "Autoridade competente",
    "Outro",
]
VERSOES_DRC = ["0.1 — rascunho", "1.0 — validado"]

# Campos escalares agrupados por seção do template-drc.md.
# (chave, rótulo, obrigatório_para_assinatura)
CAMPOS_IDENTIFICACAO = [
    ("nome", "Nome resumido da necessidade", True),
    ("unidade_demandante", "Unidade demandante", True),
    ("responsavel_demandante", "Responsável demandante (nome/cargo)", True),
    ("equipe_planejamento", "Equipe de planejamento (nomes e papéis)", False),
    ("dfd_pca", "DFD / item do PCA", False),
    ("tipo_contratacao", "Tipo de contratação", True),
    ("ata_elicitacao", "Ata de elicitação (data e referência)", False),
    ("versao_drc", "Versão do DRC", True),
    ("data", "Data (dd/mm/aaaa)", True),
]

CAMPOS_PROBLEMA = [
    ("situacao_atual", "Situação atual", False),
    ("problema", "Problema", True),
    ("afetados", "Quem é afetado", False),
    ("frequencia", "Frequência/duração", False),
    ("impacto_nao_contratar", "Impacto de não contratar", True),
    ("contratacao_anterior", "Contratação anterior semelhante", False),
]

CAMPOS_QUANTITATIVOS = [
    ("variacao", "Variação ao longo do ano/entre unidades", False),
    ("entrega", "Entrega/execução (única ou parcelada, prazos)", False),
    ("correlatas", "Contratações correlatas/interdependentes", False),
]

CAMPOS_ALTERNATIVAS = [
    ("parcelamento", "Parcelamento (pode dividir em itens/lotes? efeito sobre escala e competição)", False),
]

CAMPOS_ENTREGA = [
    ("local_prazo", "Local e prazo", False),
    ("recebimento", "Recebimento", False),
    ("instalacao", "Instalação/configuração/treinamento", False),
    ("restricoes_local", "Restrições do local", False),
]

CAMPOS_RISCOS = [
    ("providencias", "Providências antes do contrato", False),
    ("impactos_ambientais", "Impactos ambientais e mitigação", False),
]

CAMPOS_GESTAO = [
    ("fiscal_gestor", "Fiscal/gestor indicado", False),
    ("como_fiscalizar", "Como fiscalizar cada critério de aceitação", False),
    ("medicao_pagamento", "Medição e pagamento", False),
    ("ocorrencias", "Ocorrências com glosa/sanção", False),
]

CAMPOS_VALIDACAO = [
    ("declaracao_demandante", "Registro da validação do demandante", False),
    ("nivel_minimo", "Nível mínimo aceitável", False),
]

# Seções escalares: (chave_da_secao, título, definição_de_campos)
SECOES_ESCALARES = [
    ("identificacao", "Identificação", CAMPOS_IDENTIFICACAO),
    ("problema", "1. Problema e necessidade", CAMPOS_PROBLEMA),
    ("resultados_extra", "2. Resultado esperado e critérios de aceitação", [("nivel_minimo", "Nível mínimo aceitável", False)]),
    ("quantitativos_extra", "4. Quantitativos e memória de cálculo", CAMPOS_QUANTITATIVOS),
    ("alternativas_extra", "5. Alternativas consideradas", CAMPOS_ALTERNATIVAS),
    ("entrega", "7. Condições de entrega e execução", CAMPOS_ENTREGA),
    ("riscos_extra", "8. Riscos e providências prévias", CAMPOS_RISCOS),
    ("gestao", "9. Gestão, fiscalização e pagamento", CAMPOS_GESTAO),
    ("validacao", "12. Validação e histórico de versões", [("declaracao_demandante", "Registro da validação do demandante", False)]),
]

# Tabelas: chave -> (título, colunas [(chave, rótulo)])
TABELAS = {
    "resultados": ("Resultados esperados", [
        ("id", "#"), ("resultado", "Resultado esperado"), ("indicador", "Indicador"),
        ("meta", "Meta"), ("como_medir", "Como medir"), ("prazo", "Prazo"),
    ]),
    "requisitos_funcionais": ("3.1 Requisitos funcionais", [
        ("id", "ID"), ("descricao", "Descrição verificável"), ("origem", "Origem"),
        ("justificativa", "Justificativa"), ("criterio_aceitacao", "Critério de aceitação"),
        ("prioridade", "Prioridade"), ("status", "Status"),
    ]),
    "requisitos_nao_funcionais": ("3.2 Requisitos não funcionais", [
        ("id", "ID"), ("descricao", "Descrição verificável"), ("origem", "Origem"),
        ("justificativa", "Justificativa"), ("criterio_aceitacao", "Critério de aceitação"),
        ("prioridade", "Prioridade"), ("status", "Status"),
    ]),
    "requisitos_conformidade": ("3.3 Requisitos de conformidade", [
        ("id", "ID"), ("descricao", "Descrição"), ("fonte", "Fonte normativa"),
        ("como_comprovar", "Como comprovar"),
    ]),
    "restritivas": ("3.4 Exigências potencialmente restritivas", [
        ("exigencia", "Exigência"), ("requisito", "Requisito essencial que a justifica"),
        ("alternativa", "Alternativa menos restritiva avaliada"),
    ]),
    "itens": ("Itens e quantitativos", [
        ("item", "Item"), ("unidade", "Unidade"), ("quantidade", "Quantidade"),
        ("memoria", "Memória de cálculo / fonte"), ("local", "Local de entrega/execução"),
    ]),
    "alternativas": ("Alternativas consideradas", [
        ("alternativa", "Alternativa"), ("atende", "Atende aos requisitos essenciais?"),
        ("vantagens", "Vantagens"), ("desvantagens", "Desvantagens/riscos"),
        ("referencia_preco", "Referência de preço/fonte"),
    ]),
    "restricoes": ("Restrições", [
        ("restricao", "Restrição"), ("valor", "Valor/limite"), ("fonte", "Fonte"),
    ]),
    "riscos": ("Riscos", [
        ("id", "#"), ("risco", "Risco"), ("probabilidade", "Probabilidade"),
        ("impacto", "Impacto"), ("tratamento", "Tratamento / contingência"),
        ("responsavel", "Responsável"),
    ]),
    "rastreabilidade": ("Matriz de rastreabilidade", [
        ("necessidade", "Necessidade"), ("requisito", "Requisito"), ("etp", "ETP (seção)"),
        ("tr", "TR (elemento)"), ("edital", "Edital/contrato"), ("fiscalizacao", "Fiscalização"),
    ]),
    "pendencias": ("Pendências", [
        ("id", "#"), ("pendencia", "Pendência"), ("critica", "Crítica?"),
        ("responsavel", "Responsável"), ("prazo", "Prazo"), ("situacao", "Situação"),
    ]),
    "participantes": ("Participantes / assinaturas", [
        ("papel", "Papel"), ("nome", "Nome"), ("cargo", "Cargo"), ("data", "Data"),
    ]),
    "historico": ("Histórico de versões", [
        ("versao", "Versão"), ("data", "Data"), ("alteracao", "Alteração"),
        ("quem_pediu", "Quem pediu"), ("artefatos", "Artefatos impactados"),
    ]),
}

RESTRICOES_PADRAO = [
    "Orçamento / estimativa preliminar",
    "Prazo limite para a solução funcionar",
    "Padronização / norma interna / contrato vigente",
    "Sigilo",
]


def linha_vazia(tabela: str) -> dict:
    linha = {c: "" for c, _ in TABELAS[tabela][1]}
    if tabela == "pendencias":
        linha["critica"] = "não"
        linha["situacao"] = "aberta"
    if tabela in ("requisitos_funcionais", "requisitos_nao_funcionais"):
        linha["status"] = "proposto"
    return linha


def novo_drc() -> dict:
    """DRC vazio, com a estrutura completa do esquema."""
    drc: dict = {"schema": SCHEMA, "schema_version": SCHEMA_VERSION}
    for secao, _, campos in SECOES_ESCALARES:
        drc[secao] = {c: "" for c, _, _ in campos}
    drc["identificacao"]["versao_drc"] = VERSOES_DRC[0]
    drc["identificacao"]["data"] = date.today().strftime("%d/%m/%Y")
    for tabela in TABELAS:
        drc[tabela] = []
    drc["restricoes"] = [
        {"restricao": r, "valor": "", "fonte": ""} for r in RESTRICOES_PADRAO
    ]
    drc["participantes"] = [
        {"papel": p, "nome": "", "cargo": "", "data": ""}
        for p in ("Demandante", "Área técnica", "Equipe de planejamento")
    ]
    drc["historico"] = [
        {"versao": "0.1", "data": "", "alteracao": "Rascunho a partir da ata de elicitação",
         "quem_pediu": "—", "artefatos": "—"}
    ]
    return drc


def _texto(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v != v:  # NaN vindo do pandas
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def normalizar(drc: dict) -> dict:
    """Devolve um DRC com todas as chaves do esquema, textos aparados e sem linhas vazias."""
    base = novo_drc()
    out = copy.deepcopy(base)
    for secao, _, campos in SECOES_ESCALARES:
        origem = drc.get(secao) or {}
        if not isinstance(origem, dict):
            origem = {}
        for c, _, _ in campos:
            out[secao][c] = _texto(origem.get(c, ""))
    for tabela, (_, colunas) in TABELAS.items():
        if tabela not in drc:
            continue
        linhas = drc.get(tabela) or []
        novas = []
        for linha in linhas:
            if not isinstance(linha, dict):
                continue
            nova = {c: _texto(linha.get(c, "")) for c, _ in colunas}
            if tabela == "pendencias":
                nova["critica"] = nova["critica"] or "não"
                nova["situacao"] = nova["situacao"] or "aberta"
            if linha_tem_conteudo(tabela, nova):
                novas.append(nova)
        out[tabela] = novas
    return out


def linha_tem_conteudo(tabela: str, linha: dict) -> bool:
    """Uma linha conta como preenchida se tiver algum conteúdo além de valores padrão."""
    padrao = linha_vazia(tabela)
    if tabela == "restricoes":
        # as restrições padrão contam só se valor ou fonte foi informado
        return bool(linha.get("valor") or linha.get("fonte") or (
            linha.get("restricao") and linha.get("restricao") not in RESTRICOES_PADRAO))
    if tabela == "participantes":
        return bool(linha.get("nome") or linha.get("cargo") or linha.get("data"))
    if tabela == "historico":
        return any(v for v in linha.values())
    return any(linha.get(c, "") != padrao.get(c, "") for c in linha)


def conteudo_canonico(drc: dict) -> str:
    return json.dumps(normalizar(drc), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def hash_conteudo(drc: dict, tamanho: int = 10) -> str:
    """Hash curto (SHA-256) do conteúdo do DRC, para identificar a versão impressa."""
    return hashlib.sha256(conteudo_canonico(drc).encode("utf-8")).hexdigest()[:tamanho]


def nome_arquivo(drc: dict, sufixo: str) -> str:
    nome = normalizar(drc)["identificacao"]["nome"] or "sem-nome"
    slug = re.sub(r"[^a-z0-9]+", "-", _sem_acento(nome).lower()).strip("-") or "sem-nome"
    return f"drc-{slug[:50]}{sufixo}"


def _sem_acento(texto: str) -> str:
    import unicodedata
    return "".join(ch for ch in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(ch))
