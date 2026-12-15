"""Importação do DFD exportado do Compras.gov.br (PDF).

O DFD é elaborado pelo requisitante no Compras.gov.br. O app apenas lê o PDF
exportado e preenche os dados do processo, que o usuário confere e pode corrigir.
O parser foi calibrado com um DFD real exportado do Compras.gov.br (não versionado)
e é tolerante: campos não encontrados ficam vazios e são listados para conferência.
"""
from __future__ import annotations

import base64
import hashlib
import io
import re
import unicodedata
from datetime import datetime

import pdfplumber


class DFDImportacaoErro(Exception):
    pass


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip().lower()


def _linhas_pagina(page) -> list[dict]:
    """Agrupa palavras em linhas (mesmo 'top'), guardando a posição horizontal."""
    palavras = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    linhas: list[dict] = []
    for w in sorted(palavras, key=lambda w: (round(w["top"]), w["x0"])):
        for l in linhas:
            if abs(l["top"] - w["top"]) <= 2.5:
                l["palavras"].append(w)
                break
        else:
            linhas.append({"top": w["top"], "palavras": [w]})
    for l in linhas:
        l["palavras"].sort(key=lambda w: w["x0"])
        l["texto"] = " ".join(w["text"] for w in l["palavras"]).strip()
        l["x0"] = min(w["x0"] for w in l["palavras"])
    return linhas


def _eh_pagina_suap(texto: str) -> bool:
    n = _norm(texto)
    return ("suap" in n and ("codigo verificador" in n or "documento assinado eletronicamente" in n)) or \
        "copia de documento digital impresso" in n


def _texto_intervalo(linhas, ini, fim, x_min=None, x_max=None) -> str:
    partes = []
    for l in linhas[ini:fim]:
        ws = [w for w in l["palavras"] if (x_min is None or w["x0"] >= x_min) and (x_max is None or w["x0"] < x_max)]
        t = " ".join(w["text"] for w in ws).strip()
        if t and not re.fullmatch(r"\d+ de \d+", t):
            partes.append(t)
    return "\n".join(partes).strip()


SECOES = [
    ("gerais", r"^1\.\s*informa..es gerais"),
    ("justificativa", r"^2\.\s*justificativa de necessidade"),
    ("itens", r"^3\.\s*materiais\s*/\s*servi.os"),
    ("responsaveis", r"^4\.\s*respons.veis"),
    ("acompanhamento", r"^5\.\s*acompanhamento"),
    ("relacionamentos", r"^6\.\s*relacionamentos"),
]


def _achar(linhas, padrao, inicio=0, fim=None) -> int | None:
    fim = len(linhas) if fim is None else fim
    for i in range(inicio, fim):
        if re.search(padrao, _norm(linhas[i]["texto"])):
            return i
    return None


def _limpar_vazio(t: str) -> str:
    n = _norm(t)
    if n.startswith("nenhum ") or n.startswith("nenhuma "):
        return ""
    return t.strip()


def _num_br(v: str):
    v = (v or "").strip()
    if not v:
        return None
    try:
        return float(v.replace(".", "").replace(",", "."))
    except ValueError:
        return None


def _fmt_br(v: float) -> str:
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _colunas_tabela(page, topo_cab) -> dict | None:
    """Limites horizontais das colunas a partir dos retângulos do cabeçalho da tabela."""
    bordas = set()
    for r in page.rects:
        if abs(r["top"] - topo_cab) <= 3:
            bordas.add(round(r["x0"], 1))
            bordas.add(round(r["x1"], 1))
    bordas = sorted(bordas)
    if len(bordas) < 7:
        return None
    nomes = ["n", "grupo", "descricao", "qtd", "valor_unitario", "valor_total"]
    return {nome: (bordas[i], bordas[i + 1]) for i, nome in enumerate(nomes)}


def _texto_chars(chars) -> str:
    chars = sorted(chars, key=lambda c: c["x0"])
    saida, ant = [], None
    for c in chars:
        if ant is not None and c["x0"] - ant["x1"] > max(1.2, 0.25 * c["size"]) and saida and saida[-1] != " ":
            saida.append(" ")
        saida.append(c["text"])
        ant = c
    return re.sub(r"\s+", " ", "".join(saida)).strip()


def _celulas_linha(chars, cols) -> dict:
    """Separa as células de uma linha da tabela de itens.

    Nº, grupo e descrição são alinhados à esquerda; Qtd, valor unitário e valor total
    são alinhados à direita e podem invadir a coluna anterior (ex.: "12,00" na coluna Qtd).
    Por isso os números são separados pelas bordas esquerdas das colunas de valor, e a
    quantidade é o último bloco (separado por espaço) da região da descrição/Qtd.
    """
    def centro(c):
        return (c["x0"] + c["x1"]) / 2

    cel = {}
    for nome in ("n", "grupo"):
        a, b = cols[nome]
        cel[nome] = _texto_chars([c for c in chars if a - 1 <= centro(c) < b + 1])
    total_ini = cols["valor_total"][0]
    unit_ini = cols["valor_unitario"][0]
    desc_ini = cols["descricao"][0]
    cel["valor_total"] = _texto_chars([c for c in chars if c["x0"] >= total_ini - 1.0])
    cel["valor_unitario"] = _texto_chars([c for c in chars if unit_ini - 1.0 <= c["x0"] < total_ini - 1.0])
    regiao = sorted([c for c in chars if desc_ini - 1 <= c["x0"] < unit_ini - 1.0], key=lambda c: c["x0"])
    texto = _texto_chars(regiao)
    m = re.search(r"(?:^|\s)(\d[\d.,]*)$", texto)
    if m and regiao:
        cel["qtd"] = m.group(1)
        cel["descricao"] = texto[:m.start()].strip()
    else:
        cel["qtd"] = ""
        cel["descricao"] = texto
    return cel


def _itens_tabela(page, linhas, ini, fim, tipo) -> list[dict]:
    """Lê a tabela de itens entre as linhas ini e fim usando as colunas do cabeçalho."""
    cab = None
    for i in range(ini, fim):
        if re.search(r"^n.\s*do item", _norm(linhas[i]["texto"])):
            cab = i
            break
    if cab is None:
        return []
    cols = _colunas_tabela(page, linhas[cab]["top"])
    if cols is None:
        # sem bordas: usa a posição inicial dos rótulos do cabeçalho
        return []
    topo_ini = linhas[cab]["top"] + 3
    topo_fim = linhas[fim]["top"] - 2 if fim < len(linhas) else page.height
    chars = [c for c in page.chars if topo_ini < c["top"] < topo_fim and c["text"].strip()]
    # agrupa por linha
    grupos: list[dict] = []
    for c in sorted(chars, key=lambda c: (c["top"], c["x0"])):
        for g in grupos:
            if abs(g["top"] - c["top"]) <= 2.5:
                g["chars"].append(c)
                break
        else:
            grupos.append({"top": c["top"], "chars": [c]})
    itens = []
    for g in grupos:
        celulas = _celulas_linha(g["chars"], cols)
        if not any(celulas.values()):
            continue
        if re.fullmatch(r"\d+ de \d+", " ".join(v for v in celulas.values() if v)):
            continue
        if re.fullmatch(r"\d+", celulas["n"] or ""):
            itens.append({
                "tipo": tipo, "codigo": "", "classe_pdm": celulas["grupo"],
                "descricao": celulas["descricao"] or celulas["grupo"], "unidade": "",
                "quantidade": celulas["qtd"], "valor_unitario": celulas["valor_unitario"],
                "valor_total": celulas["valor_total"], "numero_item": celulas["n"],
            })
        elif itens:
            # continuação de descrição em nova linha
            for nome, destino in (("grupo", "classe_pdm"), ("descricao", "descricao")):
                if celulas[nome]:
                    itens[-1][destino] = (itens[-1][destino] + " " + celulas[nome]).strip()
    return itens


def extrair_dfd_comprasgov(conteudo: bytes) -> dict:
    """Extrai os campos do PDF do DFD. Retorna dict com 'campos', 'itens', 'responsaveis',
    'nao_encontrados', 'avisos' e 'texto'."""
    try:
        pdf = pdfplumber.open(io.BytesIO(conteudo))
    except Exception as exc:
        raise DFDImportacaoErro(f"Não foi possível abrir o PDF: {exc}") from exc
    paginas = []
    ignoradas = 0
    with pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            if _eh_pagina_suap(txt):
                ignoradas += 1
                continue
            paginas.append(page)
        if not paginas:
            raise DFDImportacaoErro("O PDF não tem páginas com texto do DFD.")
        linhas = []
        for ip, page in enumerate(paginas):
            for l in _linhas_pagina(page):
                l["pagina"] = ip
                linhas.append(l)
        texto = "\n".join(l["texto"] for l in linhas)
        if "formaliza" not in _norm(texto) or "demanda" not in _norm(texto):
            raise DFDImportacaoErro("O PDF não parece ser um Documento de Formalização da Demanda.")

        campos = {c: "" for c in (
            "numero", "area_requisitante", "data_conclusao", "uasg", "editado_por", "descricao_objeto",
            "justificativa_prioridade", "justificativa", "acompanhamento", "vinculacao")}
        avisos = []

        m = re.search(r"n[uú]mero do documento de formaliza[cç][aã]o da demanda\s*:?\s*([\w./-]+)", texto, re.I)
        if m:
            campos["numero"] = m.group(1).strip()

        idx = {}
        for nome, padrao in SECOES:
            idx[nome] = _achar(linhas, padrao)
        ordem = [n for n, _ in SECOES]

        def faixa(nome):
            i = idx.get(nome)
            if i is None:
                return None
            posteriores = [idx[o] for o in ordem[ordem.index(nome) + 1:] if idx.get(o) is not None]
            return i + 1, (min(posteriores) if posteriores else len(linhas))

        # 1. Informações gerais: tabela Área requisitante | Data da conclusão | UASG | Editado por
        f = faixa("gerais")
        if f:
            ini, fim = f
            i_desc = _achar(linhas, r"^descri..o sucinta do objeto", ini, fim)
            fim_tab = i_desc if i_desc is not None else fim
            i_cab = None
            for i in range(ini, fim_tab):
                if "area requisitante" in _norm(linhas[i]["texto"]):
                    i_cab = i
                    break
            if i_cab is not None:
                rotulos_cab = {"data", "da", "conclusao", "contratacao", "area", "requisitante",
                               "uasg", "editado", "por"}
                xs = {}
                j = i_cab
                kk = i_cab
                while kk - 1 >= ini and all(_norm(w["text"]) in rotulos_cab for w in linhas[kk - 1]["palavras"]):
                    kk -= 1
                    for w in linhas[kk]["palavras"]:
                        if _norm(w["text"]) == "data" and "data" not in xs:
                            xs["data"] = w["x0"]
                while j < fim_tab and all(_norm(w["text"]) in rotulos_cab for w in linhas[j]["palavras"]):
                    for w in linhas[j]["palavras"]:
                        tt = _norm(w["text"])
                        if tt == "data" and "data" not in xs:
                            xs["data"] = w["x0"]
                        if tt == "uasg":
                            xs["uasg"] = w["x0"]
                        if tt == "editado":
                            xs["editado"] = w["x0"]
                    j += 1
                vals = linhas[j:fim_tab]
                if vals:
                    xd = xs.get("data", 10**6)
                    xu = xs.get("uasg", 10**6)
                    xe = xs.get("editado", 10**6)

                    def col(x_min, x_max):
                        partes = []
                        for l in vals:
                            ws = [w for w in l["palavras"] if w["x0"] >= x_min and w["x0"] < x_max]
                            if ws:
                                partes.append(" ".join(w["text"] for w in ws))
                        return re.sub(r"\s+", " ", " ".join(partes)).strip()

                    campos["area_requisitante"] = col(-1, xd - 3)
                    datas = col(xd - 3, xu - 3)
                    md = re.search(r"\d{2}/\d{2}/\d{4}", datas)
                    campos["data_conclusao"] = md.group(0) if md else datas
                    us = col(xu - 3, xe - 3)
                    mu = re.search(r"\d{4,}", us)
                    campos["uasg"] = mu.group(0) if mu else us
                    campos["editado_por"] = col(xe - 3, 10**6)
            i_jp = _achar(linhas, r"^justificativa d[ae] prioridade", ini, fim)
            if i_desc is not None:
                campos["descricao_objeto"] = _texto_intervalo(linhas, i_desc + 1, i_jp if i_jp is not None else fim)
            if i_jp is not None:
                campos["justificativa_prioridade"] = _texto_intervalo(linhas, i_jp + 1, fim)

        f = faixa("justificativa")
        if f:
            campos["justificativa"] = _texto_intervalo(linhas, *f)

        itens = []
        f = faixa("itens")
        if f:
            ini, fim = f
            i_mat = _achar(linhas, r"^3\.1\s*materiais", ini, fim)
            i_srv = _achar(linhas, r"^3\.2\s*servi.os", ini, fim)
            blocos = []
            if i_mat is not None:
                blocos.append((i_mat + 1, i_srv if i_srv is not None else fim, "Material"))
            if i_srv is not None:
                blocos.append((i_srv + 1, fim, "Serviço"))
            if not blocos:
                blocos.append((ini, fim, ""))
            for a, b, tipo in blocos:
                pag = linhas[a - 1]["pagina"]
                if any(linhas[k]["pagina"] != pag for k in range(a, min(b, len(linhas)))):
                    avisos.append("Tabela de itens atravessa páginas; confira os itens.")
                itens += _itens_tabela(paginas[pag], linhas, a, b, tipo)
                if not itens and b > a:
                    trecho = _texto_intervalo(linhas, a, b)
                    if trecho and not _norm(trecho).startswith("nenhum"):
                        avisos.append(f"Itens de {tipo or 'materiais/serviços'} não lidos automaticamente: {trecho[:200]}")

        responsaveis = []
        f = faixa("responsaveis")
        if f:
            ini, fim = f
            atual = None
            pendentes_nome = []
            for i in range(ini, fim):
                t = linhas[i]["texto"]
                n = _norm(t)
                if n.startswith("todas as assinaturas") or n.startswith("de 2020") or "horario oficial de brasilia" in n:
                    continue
                m = re.match(r"^despacho\s*:\s*(.*)$", t, re.I)
                if m:
                    atual = {"despacho": m.group(1).strip(), "nome": "", "cargo": ""}
                    responsaveis.append(atual)
                    continue
                if atual is None:
                    continue
                if re.fullmatch(r"\d+ de \d+", n):
                    continue
                if not atual["nome"]:
                    atual["nome"] = t
                elif not atual["cargo"]:
                    atual["cargo"] = t
                else:
                    atual["cargo"] += " " + t

        for chave, nome in (("acompanhamento", "acompanhamento"), ("relacionamentos", "vinculacao")):
            f = faixa(nome)
            if f:
                campos[chave] = _limpar_vazio(_texto_intervalo(linhas, *f))

    # derivados
    demandante = next((r for r in responsaveis if _norm(r["despacho"]).startswith("demandante")), None)
    lancamento = next((r for r in responsaveis if "lancamento" in _norm(r["despacho"])), None)
    total = 0.0
    achou = False
    for it in itens:
        vt = _num_br(it.get("valor_total", ""))
        if vt is None:
            q, vu = _num_br(it.get("quantidade", "")), _num_br(it.get("valor_unitario", ""))
            vt = q * vu if q is not None and vu is not None else None
        if vt is not None:
            total += vt
            achou = True

    rotulos = {
        "numero": "Número do DFD", "area_requisitante": "Área requisitante",
        "data_conclusao": "Data da conclusão da contratação", "uasg": "UASG",
        "descricao_objeto": "Descrição sucinta do objeto", "justificativa": "Justificativa de necessidade",
    }
    nao = [r for c, r in rotulos.items() if not campos[c]]
    if not itens:
        nao.append("Materiais/Serviços (itens)")
    if not responsaveis:
        nao.append("Responsáveis")
    return {
        "campos": campos, "itens": itens, "responsaveis": responsaveis,
        "demandante": demandante, "responsavel_lancamento": lancamento,
        "valor_total": total if achou else None,
        "nao_encontrados": nao, "avisos": avisos, "texto": texto,
        "paginas_ignoradas": ignoradas,
    }


def aplicar_importacao(dfd: dict, extraido: dict, conteudo: bytes, nome_arquivo: str) -> dict:
    """Preenche o DFD do processo com o que foi extraído e registra o arquivo original."""
    c = extraido["campos"]
    dfd = dict(dfd)
    dfd["numero"] = c["numero"]
    dfd["uasg"] = c["uasg"]
    dfd["data_conclusao"] = c["data_conclusao"]
    dfd["descricao_objeto"] = c["descricao_objeto"]
    dfd["justificativa"] = c["justificativa"]
    dfd["justificativa_prioridade"] = c["justificativa_prioridade"]
    dfd["editado_por"] = c["editado_por"]
    dfd["acompanhamento"] = c["acompanhamento"]
    dfd["vinculacao"] = c["vinculacao"] or "Nenhum relacionamento encontrado."
    dem = extraido.get("demandante")
    area = c["area_requisitante"]
    if dem and dem.get("nome"):
        dfd["area_responsavel"] = f"{area} — {dem['nome']}" if area else dem["nome"]
        dfd["demandante"] = dem["nome"]
    else:
        dfd["area_responsavel"] = area
    dfd["area_requisitante"] = area
    lanc = extraido.get("responsavel_lancamento")
    dfd["responsavel_lancamento"] = lanc["nome"] if lanc else ""
    dfd["itens"] = [{k: v for k, v in it.items()} for it in extraido["itens"]]
    dfd["responsaveis"] = [{"nome": r["nome"], "cargo": r["cargo"], "area": area, "papel": r["despacho"]}
                           for r in extraido["responsaveis"]]
    if extraido.get("valor_total") is not None:
        dfd["estimativa_valor"] = "R$ " + _fmt_br(extraido["valor_total"])
    if extraido["itens"]:
        dfd["quantidade"] = "; ".join(
            " ".join(x for x in (it["quantidade"], (it["descricao"] or it["classe_pdm"])) if x)
            for it in extraido["itens"])
    ano = re.search(r"/(\d{4})$", c["numero"] or "")
    if ano and not dfd.get("ano_pca"):
        pass  # o número do DFD não indica o ano do PCA; não preencher
    dfd["importacao"] = {
        "arquivo_nome": nome_arquivo,
        "sha256": hashlib.sha256(conteudo).hexdigest(),
        "tamanho_bytes": len(conteudo),
        "importado_em": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "numero_dfd": c["numero"],
        "nao_encontrados": list(extraido["nao_encontrados"]),
        "paginas_ignoradas": extraido.get("paginas_ignoradas", 0),
        "pdf_base64": base64.b64encode(conteudo).decode("ascii"),
    }
    return dfd


def pdf_original(dfd: dict) -> bytes | None:
    imp = (dfd or {}).get("importacao") or {}
    b = imp.get("pdf_base64")
    if not b:
        return None
    try:
        return base64.b64decode(b)
    except Exception:
        return None
