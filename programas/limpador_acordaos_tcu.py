#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Limpador de Acórdãos do TCU — programa de desktop (Windows/Mac/Linux)
=====================================================================
Arquivo único, só biblioteca padrão do Python (nada para instalar).

Como usar no Windows:
  1. Instale o Python de python.org marcando "Add python.exe to PATH".
  2. Dê dois cliques neste arquivo — ou, no terminal:
         python limpador_acordaos_tcu.py
  3. Na janela: escolha baixar um ano direto do TCU ou abrir um CSV
     que você já tem, confira as opções e clique em "Limpar".

Também funciona por linha de comando (sem janela):
    python limpador_acordaos_tcu.py --ano 2026 --saida pasta
    python limpador_acordaos_tcu.py --csv acordao-completo-2026.csv --saida pasta

Critério aprovado (16/12/2026; itens A1/A2/A4 em 18/12/2026):
  - fora SIGILOSO e INVALIDADO;
  - tipos de controle (representação, denúncia, auditoria,
    monitoramento, consulta, levantamento, recurso, acompanhamento
    e desestatização);
  - acórdãos citados em Boletins de Jurisprudência entram mesmo fora
    dos tipos acima, EXCETO tomada de contas especial (TCE não
    entra, decisão do mantenedor em 18/12/2026);
  - Plenário e Câmaras em PASTAS SEPARADAS (colegiado é prioridade
    de busca, não corte: acórdão de Câmara também decide licitação);
  - palavra-chave de licitação/contrato NÃO corta: vira a marca
    "Tema licitação/contrato: sim/não" em cada acórdão.

Saídas (na pasta escolhida, subpasta do ano):
  - relatorio-etapas.md/.json   contagem de cada corte
  - indice-AAAA.json            todos os oficializados (metadados+sumário)
  - plenario/acordaos-AAAA-plenario-enxuto.md   só Plenário
  - camaras/acordaos-AAAA-camaras-enxuto.md     só 1ª e 2ª Câmaras
  - plenario/amostra-completa.md e camaras/amostra-completa.md
"""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import threading
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

csv.field_size_limit(2**31 - 1)  # limite seguro no Windows

URL_ANO = ("https://sites.tcu.gov.br/dados-abertos/jurisprudencia/"
           "arquivos/acordao-completo/acordao-completo-{ano}.csv")

TIPOS_CONTROLE = ("REPRESENTAÇÃO", "DENÚNCIA", "AUDITORIA", "MONITORAMENTO",
                  "CONSULTA", "LEVANTAMENTO", "RECURSO",
                  "ACOMPANHAMENTO", "DESESTATIZAÇÃO")

KW = re.compile(
    r"licita|pregão|contrat|edital|dispensa|inexigibilidade|"
    r"ata de registro|termo de referência|projeto básico|"
    r"sobrepreço|superfaturamento|habilita|credenciamento|"
    r"lei nº 14\.133|lei 14\.133|nova lei de licitações", re.I)

SECOES_COMPLETAS = [
    ("SUMARIO", "Sumário"), ("RELATORIO", "Relatório"), ("VOTO", "Voto"),
    ("ACORDAO", "Acórdão"), ("DECISAO", "Decisão"),
    ("DECLARACAOVOTO", "Declaração de voto"),
    ("VOTOCOMPLEMENTAR", "Voto complementar"),
    ("VOTOMINISTROREVISOR", "Voto do ministro revisor"),
    ("VISAOGERAL", "Visão geral (IA do TCU)"),
]

METADADOS = [
    ("KEY", "Chave (KEY)"), ("TIPO", "Tipo"), ("NUMATA", "Ata"),
    ("DATASESSAO", "Data da sessão"), ("COLEGIADO", "Colegiado"),
    ("RELATOR", "Relator"), ("SITUACAO", "Situação"), ("PROC", "Processo"),
    ("TIPOPROCESSO", "Tipo de processo"), ("ENTIDADE", "Entidade"),
    ("INTERESSADOS", "Interessados"), ("UNIDADETECNICA", "Unidade técnica"),
    ("REPRESENTANTEMP", "Representante do MP-TCU"),
    ("ADVOGADO", "Advogados"),
    ("RELATORDELIBERACAORECORRIDA", "Relator da deliberação recorrida"),
    ("MINISTROREVISOR", "Ministro revisor"),
    ("MINISTROAUTORVOTOVENCEDOR", "Autor do voto vencedor"),
    ("ACORDAOSRELACIONADOS", "Acórdãos relacionados"),
    ("RECURSOS", "Recursos"), ("QUORUM", "Quórum"),
    ("MINISTROALEGOUIMPEDIMENTOSESSAO", "Impedimentos alegados"),
    ("ASSUNTO", "Assunto"),
]


# ---------------------------------------------------------------- limpeza
def limpar_campo(s):
    if not s:
        return ""
    s = s.replace("\x96", "–").replace("\x93", "“").replace("\x94", "”")
    s = s.replace("\t", " ")
    s = re.sub(r'"(?=\s)|(?<=\s)"', "", s)
    s = s.replace('""', '"')
    s = re.sub(r"[ ]{2,}", " ", s).strip(' "')
    if s.upper() in ("NA", "N/A", "NULL") or \
            s.lower().rstrip(".") in ("não atuou", "não há", "não informado"):
        return ""
    return s


class HtmlParaMarkdown(HTMLParser):
    """HTML do TCU -> Markdown, preservando parágrafos e tabelas."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self._tabela = None
        self._linha = None
        self._celula = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._tabela = []
        elif tag == "tr" and self._tabela is not None:
            self._linha = []
        elif tag in ("td", "th") and self._linha is not None:
            self._celula = []
        elif tag in ("p", "div", "li"):
            self._emit("\n\n" + ("- " if tag == "li" else ""))
        elif tag == "br":
            self._emit("\n")
        elif tag in ("b", "strong"):
            self._emit("**")
        elif tag in ("i", "em"):
            self._emit("*")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._celula is not None:
            self._linha.append(" ".join("".join(self._celula).split()))
            self._celula = None
        elif tag == "tr" and self._linha is not None:
            if any(self._linha):
                self._tabela.append(self._linha)
            self._linha = None
        elif tag == "table" and self._tabela:
            linhas, self._tabela = self._tabela, None
            n = max(len(l) for l in linhas)
            linhas = [l + [""] * (n - len(l)) for l in linhas]
            md = ["| " + " | ".join(c.replace("|", "\\|") for c in linhas[0]) + " |",
                  "|" + "---|" * n]
            md += ["| " + " | ".join(c.replace("|", "\\|") for c in l) + " |"
                   for l in linhas[1:]]
            self._emit("\n\n" + "\n".join(md) + "\n\n")
        elif tag in ("b", "strong"):
            self._emit("**")
        elif tag in ("i", "em"):
            self._emit("*")
        elif tag in ("p", "div"):
            self._emit("\n\n")

    def _emit(self, s):
        (self._celula if self._celula is not None else self.out).append(s)

    def handle_data(self, data):
        self._emit(data.replace("\t", " "))

    def resultado(self):
        texto = "".join(self.out)
        texto = re.sub(r'"(?=\s)|(?<=\s)"', "", texto)
        texto = texto.replace('""', '"').replace("\x96", "–")
        texto = re.sub(r"[ ]{2,}", " ", texto)
        texto = re.sub(r"\n{3,}", "\n\n", texto)
        return texto.replace("****", "").replace("** **", " ").strip()


def html_para_md(s):
    """Retorna (markdown, citações estruturadas)."""
    if not s:
        return "", []
    if "<" not in s:
        return limpar_campo(html.unescape(s)), []
    p = HtmlParaMarkdown()
    p.feed(s)
    p.close()
    citacoes = []
    for m in re.finditer(r"<acordao_decisao_tcu\b([^>]*)>", s):
        attrs = dict(re.findall(r'(\w+)=["\t ]*([^"\t>]+)', m.group(1)))
        col = re.search(r'colegiado=["\t ]*(.+?)""""', m.group(1))
        if col:
            attrs["colegiado"] = " ".join(
                col.group(1).replace('"', " ").replace("\t", " ").split())
        citacoes.append({"tag": "acordao_decisao_tcu", **attrs})
    for m in re.finditer(r"<processo_tcu\b([^>]*)>", s):
        attrs = dict(re.findall(r'(\w+)=["\t ]*([^"\t>]+)', m.group(1)))
        citacoes.append({"tag": "processo_tcu", **attrs})
    return p.resultado(), citacoes



def limpar_decisao(texto):
    """Limpa restos da conversão HTML na seção da decisão (item A3).

    Remove a linha de título repetida, os asteriscos soltos que
    embrulhavam itens da decisão e as linhas 1.1-1.7 dos acórdãos
    de relação (dados já presentes nos metadados). Não toca nas
    orientações (1.8 em diante) nem nos itens 9.x.
    """
    linhas = []
    for linha in texto.splitlines():
        if re.match(r"^ACÓRDÃO Nº .*\*\*$", linha.strip()):
            continue
        # só linhas de metadados da relação; orientações decisórias
        # podem começar em 1.6/1.7 e são preservadas
        if re.match(r"^1\.[1-7]\. (Unidade|Órgão/Entidade|Entidade|"
                    r"Relator|Representante do Ministério Público|"
                    r"Unidade Técnica|Representação legal|Responsável|"
                    r"Interessados?|Advogados?)\b", linha.strip()):
            continue
        linha = re.sub(r"^\*(?=[\d\"])", "", linha)
        linha = re.sub(r"(?<![*])\*\s*$", "", linha)
        linhas.append(linha.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()


def marca_tema_licitacao(row):
    """'sim' (sumário/assunto), 'sim (pela decisão)' ou 'não' (A4)."""
    if KW.search((row.get("SUMARIO") or "") + " " +
                 (row.get("ASSUNTO") or "")):
        return "sim"
    if KW.search(row.get("ACORDAO") or ""):
        return "sim (pela decisão)"
    return "não"


def tem_tema_licitacao(row):
    return marca_tema_licitacao(row) != "não"


def citados_em_boletins(caminho):
    """Mapa (número, ano, colegiado) -> 'Boletim NNN/AAAA' (item A1)."""
    citados = {}
    if not caminho or not Path(caminho).exists():
        return citados
    for linha in Path(caminho).read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        r = json.loads(linha)
        n, a = r["acordao"].split("/")
        chave = (n, a, str(r.get("colegiado", "")).lower())
        citados.setdefault(chave, f"Boletim {r['boletim']}/{r['ano_boletim']}")
    return citados


def escrever_acordao(f, row, secoes):
    f.write(f"## {limpar_campo(row.get('TITULO', ''))}\n\n")
    for campo, rotulo in METADADOS:
        v = " ".join(html_para_md(row.get(campo, ""))[0].split())
        if v:
            f.write(f"- **{rotulo}:** {v}\n")
    f.write(f"- **Tema licitação/contrato:** {marca_tema_licitacao(row)}\n")
    if row.get("_INCLUIDO_POR"):
        f.write(f"- **Incluído por:** {row['_INCLUIDO_POR']}\n")
    citacoes = []
    for campo, rotulo in secoes:
        texto, cits = html_para_md(row.get(campo, ""))
        if campo == "ACORDAO":
            texto = limpar_decisao(texto)
        citacoes += cits
        if texto:
            f.write(f"\n### {rotulo}\n\n{texto}\n")
    if citacoes:
        vistos, linhas = set(), []
        for c in citacoes:
            chave = tuple(sorted(c.items()))
            if chave in vistos:
                continue
            vistos.add(chave)
            if c["tag"] == "acordao_decisao_tcu":
                linhas.append(f"- Acórdão {c.get('numero', '?')}/"
                              f"{c.get('ano', '?')} — {c.get('colegiado', '')}"
                              .rstrip(" —"))
            else:
                linhas.append(f"- Processo {c.get('numero', '?')}")
        f.write("\n### Citações estruturadas\n\n" + "\n".join(linhas) + "\n")
    f.write("\n---\n\n")


# ---------------------------------------------------------------- pipeline
def baixar_ano(ano, destino, log=print, progresso=None):
    """Baixa o CSV do ano direto do TCU, em streaming, com progresso."""
    url = URL_ANO.format(ano=ano)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    log(f"Baixando {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    baixado = 0
    with urllib.request.urlopen(req) as resp, destino.open("wb") as f:
        total = int(resp.headers.get("Content-Length") or 0)
        while True:
            bloco = resp.read(1024 * 256)
            if not bloco:
                break
            f.write(bloco)
            baixado += len(bloco)
            if progresso:
                progresso(baixado, total)
    log(f"Download concluído: {baixado/1e6:.0f} MB em {destino}")
    return destino


def limpar(entrada, pasta_saida, log=print, progresso=None, boletins=None):
    """Limpeza por etapas. Retorna o dicionário do relatório."""
    entrada, pasta_saida = Path(entrada), Path(pasta_saida)
    m = re.search(r"(\d{4})", entrada.name)
    ano = m.group(1) if m else "ano"
    saida = pasta_saida / ano
    saida.mkdir(parents=True, exist_ok=True)

    etapas, colegiados = Counter(), Counter()
    tipos_todos = Counter()
    tipos_sel = {"plenario": Counter(), "camaras": Counter()}
    preenchimento, caracteres = Counter(), Counter()
    indice = []
    selecionados = {"plenario": [], "camaras": []}
    tema = {"plenario": Counter(), "camaras": Counter()}
    tce_com_tema = Counter()
    citados = citados_em_boletins(boletins)
    citados_incluidos = Counter()
    tce_citados_fora = Counter()
    tamanho = entrada.stat().st_size

    log(f"Lendo {entrada.name} ({tamanho/1e6:.0f} MB)…")
    with entrada.open(encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="|")
        colunas = [c.strip(' "').upper() for c in (reader.fieldnames or [])]
        if "NUMACORDAO" not in colunas:
            raise ValueError(
                "Este CSV não parece ser o arquivo de acórdãos do TCU "
                f"(colunas encontradas: {colunas[:5]}…). "
                "Se ele passou pelo Excel, baixe o original do site.")
        for bruto in reader:
            row = {(k or "").strip(' "').upper(): (v or "")
                   for k, v in bruto.items() if k}
            etapas["0_total"] += 1
            colegiados[row.get("COLEGIADO", "")] += 1
            tipos_todos[row.get("TIPOPROCESSO", "")] += 1
            for k, v in row.items():
                if v.strip():
                    preenchimento[k] += 1
                    caracteres[k] += len(v)
            if progresso and etapas["0_total"] % 500 == 0:
                progresso(etapas["0_total"], None)
            if row.get("SITUACAO", "").upper() != "OFICIALIZADO":
                etapas["1_fora_sigiloso_invalidado"] += 1
                continue
            etapas["1_oficializados"] += 1
            indice.append({
                k: limpar_campo(row.get(k, "")) for k in
                ["KEY", "TITULO", "NUMACORDAO", "ANOACORDAO", "COLEGIADO",
                 "DATASESSAO", "RELATOR", "PROC", "TIPOPROCESSO", "ENTIDADE"]
            } | {"SUMARIO": limpar_campo(row.get("SUMARIO", ""))[:600],
                 "TEMA_LICITACAO": marca_tema_licitacao(row)})
            grupo = "plenario" if row.get("COLEGIADO") == "Plenário" else "camaras"
            etapas[f"2_{grupo}"] += 1
            tp = row.get("TIPOPROCESSO", "").upper()
            if "TOMADA DE CONTAS ESPECIAL" in tp and tem_tema_licitacao(row):
                tce_com_tema[grupo] += 1
            eh_tce = "TOMADA DE CONTAS ESPECIAL" in tp
            chave_citado = (limpar_campo(row.get("NUMACORDAO", "")),
                            limpar_campo(row.get("ANOACORDAO", "")),
                            row.get("COLEGIADO", "").lower())
            boletim_citante = citados.get(chave_citado)
            if boletim_citante and eh_tce:
                # TCE não entra, mesmo citado em boletim (18/12/2026)
                tce_citados_fora[grupo] += 1
            if not any(t in tp for t in TIPOS_CONTROLE):
                if not boletim_citante or eh_tce:
                    continue
                row["_INCLUIDO_POR"] = boletim_citante
                citados_incluidos[grupo] += 1
            etapas[f"3_selecionados_{grupo}"] += 1
            tema[grupo]["com" if tem_tema_licitacao(row) else "sem"] += 1
            tipos_sel[grupo][row.get("TIPOPROCESSO", "")] += 1
            selecionados[grupo].append(row)

    log("Gerando arquivos de saída…")
    sha = hashlib.sha256()
    with entrada.open("rb") as fh:
        for bloco in iter(lambda: fh.read(1024 * 1024), b""):
            sha.update(bloco)

    relatorio = {
        "arquivo": entrada.name, "bytes": tamanho,
        "sha256": sha.hexdigest(), "colunas": colunas,
        "etapas": dict(etapas),
        "plenario": {
            "selecionados": len(selecionados["plenario"]),
            "com_tema_licitacao": tema["plenario"]["com"],
            "sem_tema_licitacao": tema["plenario"]["sem"],
            "tipos_processo": dict(tipos_sel["plenario"].most_common()),
            "tce_com_tema_fora_do_corte": tce_com_tema["plenario"],
            "citados_em_boletins_incluidos": citados_incluidos["plenario"],
            "tce_citados_em_boletins_fora": tce_citados_fora["plenario"],
        },
        "camaras": {
            "selecionados": len(selecionados["camaras"]),
            "com_tema_licitacao": tema["camaras"]["com"],
            "sem_tema_licitacao": tema["camaras"]["sem"],
            "tipos_processo": dict(tipos_sel["camaras"].most_common()),
            "tce_com_tema_fora_do_corte": tce_com_tema["camaras"],
            "citados_em_boletins_incluidos": citados_incluidos["camaras"],
            "tce_citados_em_boletins_fora": tce_citados_fora["camaras"],
        },
        "colegiados": dict(colegiados),
        "tipos_processo_todos": dict(tipos_todos.most_common()),
        "preenchimento_por_campo": {c: preenchimento[c] for c in colunas},
        "caracteres_por_campo": {c: caracteres[c] for c in colunas},
    }
    (saida / "relatorio-etapas.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
    (saida / f"indice-{ano}.json").write_text(
        json.dumps(indice, ensure_ascii=False), encoding="utf-8")

    rotulos = {"plenario": "Plenário", "camaras": "Câmaras (1ª e 2ª)"}
    for grupo, lista in selecionados.items():
        pasta = saida / grupo
        pasta.mkdir(parents=True, exist_ok=True)
        with (pasta / f"acordaos-{ano}-{grupo}-enxuto.md").open(
                "w", encoding="utf-8") as f:
            f.write(f"# Acórdãos TCU {ano} — {rotulos[grupo]}, tipos de "
                    f"controle (enxuto)\n\n"
                    f"> {len(lista)} acórdãos ({tema[grupo]['com']} com tema "
                    f"licitação/contrato no sumário/assunto, "
                    f"{tema[grupo]['sem']} sem a marca). Metadados + sumário "
                    f"+ decisão; relatório/voto sob demanda.\n\n---\n\n")
            for row in lista:
                escrever_acordao(f, row, [("SUMARIO", "Sumário"),
                                          ("ACORDAO", "Acórdão")])
        with (pasta / "amostra-completa.md").open("w", encoding="utf-8") as f:
            f.write(f"# Amostra completa {ano} — {rotulos[grupo]}, "
                    f"3 acórdãos com relatório e voto\n\n---\n\n")
            for row in lista[:3]:
                escrever_acordao(f, row, SECOES_COMPLETAS)

    md = [f"# Limpeza {ano} — relatório por etapas\n",
          f"- Arquivo: `{entrada.name}` ({tamanho/1e6:.0f} MB)",
          f"- SHA-256: `{sha.hexdigest()}`",
          f"- Colunas: {len(colunas)}\n",
          "| Etapa | Registros |", "|---|---:|",
          f"| 0. Total no CSV original | {etapas['0_total']} |",
          f"| 1a. Fora: sigiloso/invalidado | {etapas['1_fora_sigiloso_invalidado']} |",
          f"| 1b. Oficializados (índice) | {etapas['1_oficializados']} |",
          f"| 2a. Plenário | {etapas['2_plenario']} |",
          f"| 2b. Câmaras (1ª e 2ª) | {etapas['2_camaras']} |",
          f"| 3a. Selecionados Plenário (pasta plenario/) | {len(selecionados['plenario'])} |",
          f"| — com tema licitação/contrato | {tema['plenario']['com']} |",
          f"| — sem a marca (mantidos) | {tema['plenario']['sem']} |",
          f"| 3b. Selecionados Câmaras (pasta camaras/) | {len(selecionados['camaras'])} |",
          f"| — com tema licitação/contrato | {tema['camaras']['com']} |",
          f"| — sem a marca (mantidos) | {tema['camaras']['sem']} |"]
    for grupo in ("plenario", "camaras"):
        md.append(f"\n## Tipos de processo — {rotulos[grupo]}\n")
        md += [f"- {t}: {n}" for t, n in tipos_sel[grupo].most_common()]
    md.append(f"\nCitados em boletins incluídos fora dos tipos de "
              f"controle (item A1): {citados_incluidos['plenario']} do "
              f"Plenário e {citados_incluidos['camaras']} das Câmaras. "
              f"TCE citados em boletins continuam fora: "
              f"{tce_citados_fora['plenario']} do Plenário e "
              f"{tce_citados_fora['camaras']} das Câmaras.")
    md.append(f"\nFora do corte: tomada de contas especial não entra, "
              f"mesmo com tema licitação/contrato — "
              f"{tce_com_tema['plenario']} TCE do Plenário e "
              f"{tce_com_tema['camaras']} TCE das Câmaras têm a marca de "
              f"tema e ficaram fora das pastas. Eles permanecem no índice "
              f"completo do ano.")
    (saida / "relatorio-etapas.md").write_text("\n".join(md) + "\n",
                                               encoding="utf-8")
    total_sel = len(selecionados["plenario"]) + len(selecionados["camaras"])
    log(f"Pronto: {len(selecionados['plenario'])} do Plenário e "
        f"{len(selecionados['camaras'])} das Câmaras em {saida}")
    relatorio["pasta_saida"] = str(saida)
    relatorio["total_selecionados"] = total_sel
    return relatorio


# ---------------------------------------------------------------- janela
def janela():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    raiz = tk.Tk()
    raiz.title("Limpador de Acórdãos do TCU")
    raiz.geometry("640x520")
    raiz.minsize(560, 460)

    ano_var = tk.StringVar(value="2026")
    csv_var = tk.StringVar()
    saida_var = tk.StringVar(value=str(Path.home() / "acordaos-tcu-limpos"))
    modo_var = tk.StringVar(value="baixar")

    frm = ttk.Frame(raiz, padding=14)
    frm.pack(fill="both", expand=True)
    ttk.Label(frm, text="Limpador de Acórdãos do TCU",
              font=("", 15, "bold")).pack(anchor="w")
    ttk.Label(frm, text="Critério: oficializados → tipos de controle, com "
                        "Plenário e Câmaras em pastas separadas. "
                        "Palavra-chave de licitação vira marca, não corte.",
              wraplength=600).pack(anchor="w", pady=(2, 12))

    ttk.Radiobutton(frm, text="Baixar do site do TCU o ano:",
                    variable=modo_var, value="baixar").pack(anchor="w")
    linha1 = ttk.Frame(frm); linha1.pack(fill="x", padx=24, pady=2)
    ttk.Combobox(linha1, textvariable=ano_var, width=8, state="readonly",
                 values=[str(a) for a in range(2026, 1991, -1)]).pack(side="left")
    ttk.Label(linha1, text="(arquivo de ~400 MB; o download leva 1–3 min)"
              ).pack(side="left", padx=8)

    ttk.Radiobutton(frm, text="Usar um CSV que já tenho:",
                    variable=modo_var, value="arquivo").pack(anchor="w", pady=(10, 0))
    linha2 = ttk.Frame(frm); linha2.pack(fill="x", padx=24, pady=2)
    ttk.Entry(linha2, textvariable=csv_var).pack(side="left", fill="x", expand=True)

    def escolher_csv():
        caminho = filedialog.askopenfilename(
            title="Escolha o CSV de acórdãos do TCU",
            filetypes=[("CSV", "*.csv"), ("Todos", "*.*")])
        if caminho:
            csv_var.set(caminho)
            modo_var.set("arquivo")
    ttk.Button(linha2, text="Procurar…", command=escolher_csv).pack(side="left", padx=6)

    ttk.Label(frm, text="Pasta de saída:").pack(anchor="w", pady=(12, 0))
    linha3 = ttk.Frame(frm); linha3.pack(fill="x", pady=2)
    ttk.Entry(linha3, textvariable=saida_var).pack(side="left", fill="x", expand=True)

    def escolher_saida():
        caminho = filedialog.askdirectory(title="Pasta de saída")
        if caminho:
            saida_var.set(caminho)
    ttk.Button(linha3, text="Procurar…", command=escolher_saida).pack(side="left", padx=6)

    barra = ttk.Progressbar(frm, mode="indeterminate")
    barra.pack(fill="x", pady=(14, 6))
    log_txt = tk.Text(frm, height=10, state="disabled", wrap="word")
    log_txt.pack(fill="both", expand=True)

    def log(msg):
        def _escrever():
            log_txt.config(state="normal")
            log_txt.insert("end", str(msg) + "\n")
            log_txt.see("end")
            log_txt.config(state="disabled")
        raiz.after(0, _escrever)

    botao = ttk.Button(frm, text="Limpar")
    botao.pack(pady=(10, 0))

    def executar():
        botao.config(state="disabled")
        barra.start(12)

        def trabalho():
            try:
                saida = Path(saida_var.get()).expanduser()
                if modo_var.get() == "baixar":
                    ano = ano_var.get()
                    csv_path = saida / f"acordao-completo-{ano}.csv"
                    if csv_path.exists() and csv_path.stat().st_size > 10_000_000:
                        log(f"Usando o CSV já baixado: {csv_path}")
                    else:
                        baixar_ano(ano, csv_path, log=log)
                else:
                    csv_path = Path(csv_var.get()).expanduser()
                    if not csv_path.exists():
                        raise FileNotFoundError(f"Arquivo não encontrado: {csv_path}")
                rel = limpar(csv_path, saida, log=log)
                log(f"\nArquivos gerados em: {rel['pasta_saida']}")
                raiz.after(0, lambda: messagebox.showinfo(
                    "Pronto",
                    f"{rel['plenario']['selecionados']} acórdãos do Plenário e "
                    f"{rel['camaras']['selecionados']} das Câmaras.\n\n"
                    f"Arquivos em:\n{rel['pasta_saida']}"))
            except Exception as e:  # mostra o erro, nunca falha em silêncio
                log(f"\nERRO: {e}")
                raiz.after(0, lambda: messagebox.showerror("Erro", str(e)))
            finally:
                raiz.after(0, barra.stop)
                raiz.after(0, lambda: botao.config(state="normal"))

        threading.Thread(target=trabalho, daemon=True).start()

    botao.config(command=executar)
    raiz.mainloop()


def main():
    ap = argparse.ArgumentParser(description="Limpador de Acórdãos do TCU")
    ap.add_argument("--ano", help="baixar este ano do TCU e limpar")
    ap.add_argument("--csv", help="limpar um CSV já baixado")
    ap.add_argument("--saida", default=str(Path.home() / "acordaos-tcu-limpos"),
                    help="pasta de saída")
    ap.add_argument("--boletins",
                    default="boletins-jurisprudencia/boletim-jurisprudencia.jsonl",
                    help="JSONL dos boletins p/ incluir citados (exceto TCE)")
    args = ap.parse_args()

    if not args.ano and not args.csv:
        janela()  # sem argumentos: abre a janela
        return
    saida = Path(args.saida).expanduser()
    if args.ano:
        csv_path = saida / f"acordao-completo-{args.ano}.csv"
        if not (csv_path.exists() and csv_path.stat().st_size > 10_000_000):
            baixar_ano(args.ano, csv_path)
    else:
        csv_path = Path(args.csv).expanduser()
    limpar(csv_path, saida, boletins=args.boletins)


if __name__ == "__main__":
    main()
