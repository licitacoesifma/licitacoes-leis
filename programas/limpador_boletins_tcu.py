#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Limpador de Boletins de Jurisprudência do TCU — desktop (Windows/Mac/Linux)
============================================================================
Arquivo único, só biblioteca padrão do Python (nada para instalar).
Mesmo modus operandi do limpador de acórdãos.

Como usar no Windows:
  1. Instale o Python de python.org marcando "Add python.exe to PATH".
  2. Dê dois cliques em ABRIR-LIMPADOR-BOLETINS.bat — ou, no terminal:
         python limpador_boletins_tcu.py
  3. Na janela: baixe o CSV direto do TCU ou abra um que você já tem,
     confira o período (padrão 2019–2026) e clique em "Limpar".

Também funciona por linha de comando (sem janela):
    python limpador_boletins_tcu.py --baixar --saida pasta
    python limpador_boletins_tcu.py --csv boletim-jurisprudencia.csv --saida pasta
    python limpador_boletins_tcu.py --csv boletim.csv --de 2021 --ate 2026

O lixo que ele remove do CSV oficial (5 colunas: KEY, TITULO, ENUNCIADO,
REFERENCIA, TEXTOACORDAO):
  - tag XML <acordao_decisao_tcu ...> no TEXTOACORDAO: vira campos
    estruturados (acórdão, ano, colegiado, tipo, relator);
  - HTML e entidades dentro do enunciado;
  - enunciado duplicado entre boletins (mantém o boletim mais recente);
  - REFERENCIA vazia (95% das linhas) não vira campo vazio no Markdown;
  - espaços/tabs/aspas excedentes.

Saídas (na pasta escolhida):
  - temas/*.md + temas/indice-temas.md   Markdown por tema (Licitações,
    Contratos e os demais), mais recentes primeiro;
  - boletim-jurisprudencia-AAAA-AAAA.jsonl  base compacta p/ IA processar;
  - indice-boletins-AAAA-AAAA.json       índice dos boletins do período;
  - relatorio.md/.json                   contagem de cada etapa da limpeza.

A classificação por tema é por palavra-chave no enunciado (dicionário
TEMAS abaixo, editável) — regra visível, não é IA. Um enunciado pode
estar em mais de um tema.
"""
import argparse
import collections
import csv
import hashlib
import html
import json
import re
import sys
import threading
import unicodedata
import urllib.request
from pathlib import Path

csv.field_size_limit(2**31 - 1)

URL_CSV = ("https://sites.tcu.gov.br/dados-abertos/jurisprudencia/"
           "arquivos/boletim-jurisprudencia/boletim-jurisprudencia.csv")

# --- EDITE AQUI para personalizar os temas ---
TEMAS = {
    'Licitações': ['licitacao', 'licitatorio', 'pregao', 'edital', 'habilitacao',
                   'dispensa', 'inexigibilidade', 'concorrencia', 'registro de precos',
                   'ata de registro', 'certame', 'licitante'],
    'Contratos': ['contrato', 'contratual', 'contratada', 'contratante', 'aditivo',
                  'alteracao contratual', 'execucao contratual', 'fiscal do contrato',
                  'rescisao', 'repactuacao', 'reequilibrio', 'termo aditivo',
                  'subcontratacao', 'terceirizacao'],
    'Tomada de Contas e Responsabilidade': ['tomada de contas', 'debito', 'ressarcimento',
                                            'dano ao erario', 'responsabilizacao'],
    'Pessoal e Remuneração': ['servidor', 'magistrado', 'subsidio', 'remuneracao',
                              'aposentadoria', 'pensao', 'concurso publico',
                              'cargo em comissao', 'funcao de confianca'],
    'Prescrição e Prazos': ['prescricao', 'prescricional'],
    'Orçamento, Finanças e Repasses': ['orcamento', 'dotacao', 'empenho', 'repasse',
                                       'transferencia', 'convenio', 'superfaturamento', 'sobrepreco'],
    'Saúde': ['saude', 'sus', 'fundo nacional de saude'],
    'Obras e Engenharia': ['obra publica', 'obra', 'engenharia'],
    'Controle, Auditoria e Fiscalização': ['auditoria', 'fiscalizacao', 'controle externo',
                                           'levantamento', 'monitoramento', 'representacao',
                                           'denuncia', 'consulta'],
    'Processo, Recursos e Sanções': ['recurso', 'nulidade', 'multa', 'sancao', 'embargos',
                                     'defesa', 'contraditorio', 'admissibilidade'],
}
# --- FIM DA PARTE EDITÁVEL ---


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '')
                   if unicodedata.category(c) != 'Mn').lower()


def _palavra_regex(kw):
    # Palavra inteira com plural opcional: "dispensa" não casa "dispensável".
    return re.compile(r'\b' + re.escape(kw) + r'(?:s|es)?\b')


_TEMAS_RE = {t: [_palavra_regex(k) for k in ks] for t, ks in TEMAS.items()}


def temas_de(texto):
    n = norm(texto)
    return [t for t, res in _TEMAS_RE.items() if any(r.search(n) for r in res)]


def slug(t):
    return re.sub(r'-+', '-', norm(t).replace(',', '').replace(' ', '-')).strip('-')


def limpar_texto(s):
    if not s:
        return ""
    s = html.unescape(s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace("\x96", "–").replace("\t", " ")
    s = re.sub(r'\s+', ' ', s).strip(' "')
    return "" if s.upper() in ("NA", "N/A", "NULL") else s


def parse_linha(row):
    """Uma linha do CSV -> registro limpo (ou None se inutilizável)."""
    m = re.search(r'(\d+)\s*/\s*(\d{4})', row.get("TITULO") or "")
    if not m:
        return None
    boletim, ano_boletim = int(m.group(1)), int(m.group(2))
    enunciado = limpar_texto(row.get("ENUNCIADO"))
    if not enunciado:
        return None
    texto = row.get("TEXTOACORDAO") or ""
    tag = re.search(
        r'<acordao_decisao_tcu\s+colegiado="([^"]+)"\s+numero="(\d+)"\s+'
        r'ano="(\d{4})"', texto)
    resto = re.search(r'\)\s*$', texto)
    tipo_relator = re.search(r'\(([^,]+),\s*Relator[a]?\s+([^)]+)\)', texto)
    return {
        "key": (row.get("KEY") or "").strip(),
        "boletim": boletim,
        "ano_boletim": ano_boletim,
        "enunciado": enunciado,
        "referencia": limpar_texto(row.get("REFERENCIA")),
        "acordao": f"{tag.group(2)}/{tag.group(3)}" if tag else "",
        "colegiado": tag.group(1) if tag else "",
        "tipo": tipo_relator.group(1).strip() if tipo_relator else "",
        "relator": tipo_relator.group(2).strip() if tipo_relator else "",
        "_resto_ok": bool(resto),
    }


def baixar(destino, log=print):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    log(f"Baixando {URL_CSV}")
    req = urllib.request.Request(URL_CSV, headers={"User-Agent": "Mozilla/5.0"})
    baixado = 0
    with urllib.request.urlopen(req) as resp, destino.open("wb") as f:
        while True:
            bloco = resp.read(1024 * 256)
            if not bloco:
                break
            f.write(bloco)
            baixado += len(bloco)
    log(f"Download concluído: {baixado/1e6:.1f} MB em {destino}")
    return destino


def limpar(entrada, pasta_saida, de=2019, ate=2026, log=print):
    entrada, saida = Path(entrada), Path(pasta_saida)
    saida.mkdir(parents=True, exist_ok=True)
    etapas = collections.Counter()

    with entrada.open(encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="|")
        colunas = [c.strip(' "').upper() for c in (reader.fieldnames or [])]
        if "ENUNCIADO" not in colunas:
            raise ValueError(
                "Este CSV não parece ser o de boletins do TCU "
                f"(colunas: {colunas[:5]}…). Baixe o original do site.")
        registros = []
        for bruto in reader:
            etapas["0_total_csv"] += 1
            row = {(k or "").strip(' "').upper(): (v or "")
                   for k, v in bruto.items() if k}
            reg = parse_linha(row)
            if reg is None:
                etapas["1_descartados_sem_boletim_ou_enunciado"] += 1
                continue
            if not (de <= reg["ano_boletim"] <= ate):
                etapas["2_fora_do_periodo"] += 1
                continue
            registros.append(reg)

    # Dedupe: mesmo enunciado + mesmo acórdão em boletins diferentes
    # (acontece de um boletim repetir enunciado do anterior).
    por_conteudo = {}
    for reg in registros:
        chave = (reg["enunciado"], reg["acordao"])
        atual = por_conteudo.get(chave)
        if atual is None or (reg["ano_boletim"], reg["boletim"]) > \
                (atual["ano_boletim"], atual["boletim"]):
            por_conteudo[chave] = reg
    etapas["3_duplicados_removidos"] = len(registros) - len(por_conteudo)
    registros = sorted(por_conteudo.values(),
                       key=lambda r: (r["ano_boletim"], r["boletim"]),
                       reverse=True)
    etapas["4_enunciados_limpos"] = len(registros)
    boletins = sorted({(r["boletim"], r["ano_boletim"]) for r in registros})
    etapas["boletins_no_periodo"] = len(boletins)

    for reg in registros:
        reg["temas"] = temas_de(reg["enunciado"])
    por_tema = collections.defaultdict(list)
    for reg in registros:
        for tema in reg["temas"] or ["Outros"]:
            por_tema[tema].append(reg)

    log("Gerando arquivos de saída…")
    periodo = f"{de}-{ate}"
    with (saida / f"boletim-jurisprudencia-{periodo}.jsonl").open(
            "w", encoding="utf-8") as f:
        for reg in registros:
            f.write(json.dumps(
                {k: reg[k] for k in
                 ("key", "boletim", "ano_boletim", "enunciado", "referencia",
                  "acordao", "colegiado", "tipo", "relator", "temas")},
                ensure_ascii=False) + "\n")

    indice = [{"boletim": b, "ano": a,
               "enunciados": sum(1 for r in registros
                                 if r["boletim"] == b and r["ano_boletim"] == a)}
              for b, a in sorted(boletins, reverse=True)]
    (saida / f"indice-boletins-{periodo}.json").write_text(
        json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")

    pasta_temas = saida / "temas"
    pasta_temas.mkdir(exist_ok=True)
    total_atribuicoes = sum(len(v) for v in por_tema.values())
    ordem = sorted(por_tema.items(), key=lambda x: -len(x[1]))
    with (pasta_temas / "indice-temas.md").open("w", encoding="utf-8") as f:
        f.write(f"# Boletins de Jurisprudência do TCU — por tema ({de}–{ate})\n\n")
        f.write(f"Total: **{len(registros)} enunciados**, {len(boletins)} boletins "
                f"({boletins[0][0]}/{boletins[0][1]} a "
                f"{boletins[-1][0]}/{boletins[-1][1]}).\n\n")
        f.write("Classificação por palavra-chave no enunciado — dicionário "
                "`TEMAS` em `limpador_boletins_tcu.py`. Um enunciado pode "
                f"estar em mais de um tema, por isso a soma ({total_atribuicoes}) "
                f"é maior que {len(registros)}.\n\n")
        f.write("| Tema | Enunciados | Arquivo |\n|---|---:|---|\n")
        for tema, lst in ordem:
            f.write(f"| {tema} | {len(lst)} | [{slug(tema)}.md]({slug(tema)}.md) |\n")
        f.write("\n## Como usar\n\n"
                "- Para pesquisar um tema, abra só o arquivo daquele tema.\n"
                "- Cada entrada traz boletim, acórdão, colegiado, tipo, "
                "relator e os outros temas dela.\n"
                "- O enunciado retrata o entendimento do TCU, mas não é "
                "resumo oficial: confirme no acórdão antes de citar.\n")

    for tema, lst in ordem:
        with (pasta_temas / f"{slug(tema)}.md").open("w", encoding="utf-8") as f:
            f.write(f"# {tema} — Boletins de Jurisprudência do TCU ({de}–{ate})\n\n")
            f.write(f"{len(lst)} enunciados.\n\n")
            boletim_atual = None
            for reg in lst:  # já vem do mais recente para o mais antigo
                chave = f"{reg['boletim']}/{reg['ano_boletim']}"
                if chave != boletim_atual:
                    boletim_atual = chave
                    f.write(f"## Boletim {chave}\n\n")
                f.write(f"### Acórdão {reg['acordao']} — {reg['colegiado']}\n\n")
                if reg["tipo"] or reg["relator"]:
                    f.write(f"({reg['tipo']}, Relator {reg['relator']})\n\n")
                f.write(f"{reg['enunciado']}\n\n")
                if reg["referencia"]:
                    f.write(f"Referência: {reg['referencia']}\n\n")
                outros = [t for t in reg["temas"] if t != tema]
                if outros:
                    f.write(f"Temas: {', '.join(outros)}.\n\n")

    sha = hashlib.sha256(entrada.read_bytes()).hexdigest()
    relatorio = {
        "arquivo": entrada.name, "bytes": entrada.stat().st_size,
        "sha256": sha, "periodo": [de, ate], "etapas": dict(etapas),
        "boletim_mais_recente": f"{boletins[-1][0]}/{boletins[-1][1]}",
        "enunciados_por_tema": {t: len(v) for t, v in ordem},
    }
    (saida / "relatorio.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# Limpeza dos boletins {de}–{ate} — relatório\n",
          f"- Arquivo: `{entrada.name}` ({entrada.stat().st_size/1e6:.1f} MB)",
          f"- SHA-256: `{sha}`\n",
          "| Etapa | Registros |", "|---|---:|",
          f"| 0. Linhas no CSV original | {etapas['0_total_csv']} |",
          f"| 1. Descartados (sem boletim/enunciado) | {etapas['1_descartados_sem_boletim_ou_enunciado']} |",
          f"| 2. Fora do período {de}–{ate} | {etapas['2_fora_do_periodo']} |",
          f"| 3. Duplicados removidos | {etapas['3_duplicados_removidos']} |",
          f"| 4. Enunciados limpos | {etapas['4_enunciados_limpos']} |",
          f"| Boletins no período | {etapas['boletins_no_periodo']} "
          f"(até {boletins[-1][0]}/{boletins[-1][1]}) |",
          "\n## Enunciados por tema\n"]
    md += [f"- {t}: {len(v)}" for t, v in ordem]
    (saida / "relatorio.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    log(f"Pronto: {len(registros)} enunciados de {len(boletins)} boletins "
        f"({de}–{ate}) em {saida}")
    relatorio["pasta_saida"] = str(saida)
    return relatorio


# ---------------------------------------------------------------- janela
def janela():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    raiz = tk.Tk()
    raiz.title("Limpador de Boletins de Jurisprudência do TCU")
    raiz.geometry("640x520")
    raiz.minsize(560, 460)

    modo_var = tk.StringVar(value="baixar")
    csv_var = tk.StringVar()
    de_var = tk.StringVar(value="2019")
    ate_var = tk.StringVar(value="2026")
    saida_var = tk.StringVar(value=str(Path.home() / "boletins-tcu-limpos"))

    frm = ttk.Frame(raiz, padding=14)
    frm.pack(fill="both", expand=True)
    ttk.Label(frm, text="Limpador de Boletins de Jurisprudência do TCU",
              font=("", 14, "bold")).pack(anchor="w")
    ttk.Label(frm, text="Limpa o CSV oficial (tag XML, HTML, duplicados) e "
                        "gera Markdown por tema + base JSONL.",
              wraplength=600).pack(anchor="w", pady=(2, 12))

    ttk.Radiobutton(frm, text="Baixar o CSV atualizado do site do TCU (~4 MB)",
                    variable=modo_var, value="baixar").pack(anchor="w")
    ttk.Radiobutton(frm, text="Usar um CSV que já tenho:",
                    variable=modo_var, value="arquivo").pack(anchor="w", pady=(8, 0))
    linha = ttk.Frame(frm); linha.pack(fill="x", padx=24, pady=2)
    ttk.Entry(linha, textvariable=csv_var).pack(side="left", fill="x", expand=True)

    def escolher_csv():
        caminho = filedialog.askopenfilename(
            title="Escolha o boletim-jurisprudencia.csv",
            filetypes=[("CSV", "*.csv"), ("Todos", "*.*")])
        if caminho:
            csv_var.set(caminho)
            modo_var.set("arquivo")
    ttk.Button(linha, text="Procurar…", command=escolher_csv).pack(side="left", padx=6)

    linha2 = ttk.Frame(frm); linha2.pack(fill="x", pady=(12, 2))
    ttk.Label(linha2, text="Período: de").pack(side="left")
    ttk.Combobox(linha2, textvariable=de_var, width=7, state="readonly",
                 values=[str(a) for a in range(2013, 2027)]).pack(side="left", padx=4)
    ttk.Label(linha2, text="até").pack(side="left")
    ttk.Combobox(linha2, textvariable=ate_var, width=7, state="readonly",
                 values=[str(a) for a in range(2013, 2027)]).pack(side="left", padx=4)

    ttk.Label(frm, text="Pasta de saída:").pack(anchor="w", pady=(10, 0))
    linha3 = ttk.Frame(frm); linha3.pack(fill="x", pady=2)
    ttk.Entry(linha3, textvariable=saida_var).pack(side="left", fill="x", expand=True)

    def escolher_saida():
        caminho = filedialog.askdirectory(title="Pasta de saída")
        if caminho:
            saida_var.set(caminho)
    ttk.Button(linha3, text="Procurar…", command=escolher_saida).pack(side="left", padx=6)

    barra = ttk.Progressbar(frm, mode="indeterminate")
    barra.pack(fill="x", pady=(14, 6))
    log_txt = tk.Text(frm, height=9, state="disabled", wrap="word")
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
                    csv_path = baixar(saida / "boletim-jurisprudencia.csv", log=log)
                else:
                    csv_path = Path(csv_var.get()).expanduser()
                    if not csv_path.exists():
                        raise FileNotFoundError(f"Arquivo não encontrado: {csv_path}")
                rel = limpar(csv_path, saida, int(de_var.get()),
                             int(ate_var.get()), log=log)
                log(f"\nArquivos gerados em: {rel['pasta_saida']}")
                raiz.after(0, lambda: messagebox.showinfo(
                    "Pronto",
                    f"{rel['etapas'].get('4_enunciados_limpos', 0)} enunciados "
                    f"limpos, até o boletim {rel['boletim_mais_recente']}.\n\n"
                    f"Arquivos em:\n{rel['pasta_saida']}"))
            except Exception as e:
                log(f"\nERRO: {e}")
                raiz.after(0, lambda: messagebox.showerror("Erro", str(e)))
            finally:
                raiz.after(0, barra.stop)
                raiz.after(0, lambda: botao.config(state="normal"))

        threading.Thread(target=trabalho, daemon=True).start()

    botao.config(command=executar)
    raiz.mainloop()


def main():
    ap = argparse.ArgumentParser(
        description="Limpador de Boletins de Jurisprudência do TCU")
    ap.add_argument("--baixar", action="store_true",
                    help="baixar o CSV atualizado do TCU e limpar")
    ap.add_argument("--csv", help="limpar um CSV já baixado")
    ap.add_argument("--de", type=int, default=2019, help="ano inicial")
    ap.add_argument("--ate", type=int, default=2026, help="ano final")
    ap.add_argument("--saida", default=str(Path.home() / "boletins-tcu-limpos"))
    args = ap.parse_args()

    if not args.baixar and not args.csv:
        janela()
        return
    saida = Path(args.saida).expanduser()
    csv_path = baixar(saida / "boletim-jurisprudencia.csv") if args.baixar \
        else Path(args.csv).expanduser()
    limpar(csv_path, saida, args.de, args.ate)


if __name__ == "__main__":
    main()
