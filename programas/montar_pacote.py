#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Monta a saída dos limpadores na estrutura do repositório licitacoes-leis.
Usado pelos workflows do GitHub Actions (e pode rodar local).

Uso (a partir da raiz do repositório):
    python programas/montar_pacote.py boletins <pasta_saida_boletins>
    python programas/montar_pacote.py acordaos <pasta_saida_acordaos> <ano>

- Boletins: copia temas/*.md e grava JSONL/índice com nome fixo
  (sem período no nome, para a automação não quebrar na virada do ano).
- Acórdãos: fatia o enxuto de plenario/ e camaras/ e o índice completo
  em partes de até ~2,7 MB, cortadas entre acórdãos/registros.
Valida contagens mínimas e falha (sem montar nada) se a base vier
quebrada — melhor o workflow falhar do que publicar base errada.
"""
import json
import re
import shutil
import sys
from pathlib import Path

LIMITE = 2_700_000  # abaixo do limite de upload do conector GitHub (~2,79 MB)
RAIZ = Path.cwd()


def fatiar_md(origem: Path, destino_dir: Path, nome_base: str) -> int:
    texto = origem.read_text(encoding="utf-8")
    cab, _, resto = texto.partition("\n---\n")
    blocos = ["## ACÓRDÃO " + b for b in resto.split("\n## ACÓRDÃO ")[1:]]
    partes, atual, tam = [], [], len(cab.encode()) + 10
    for b in blocos:
        tb = len(b.encode()) + 1
        if atual and tam + tb > LIMITE:
            partes.append(atual)
            atual, tam = [], len(cab.encode()) + 10
        atual.append(b)
        tam += tb
    if atual:
        partes.append(atual)
    destino_dir.mkdir(parents=True, exist_ok=True)
    for i, parte in enumerate(partes, 1):
        nome = f"{nome_base}-parte{i}.md" if len(partes) > 1 else f"{nome_base}.md"
        conteudo = cab + f"\n\n> Parte {i} de {len(partes)}.\n\n---\n\n" + "\n".join(parte)
        (destino_dir / nome).write_text(conteudo, encoding="utf-8")
    return len(blocos)


def fatiar_indice(origem: Path, destino_dir: Path, ano: str) -> int:
    registros = json.loads(origem.read_text(encoding="utf-8"))
    destino_dir.mkdir(parents=True, exist_ok=True)
    partes, atual, tam = [], [], 0
    for r in registros:
        linha = json.dumps(r, ensure_ascii=False)
        tb = len(linha.encode()) + 1
        if atual and tam + tb > LIMITE:
            partes.append(atual)
            atual, tam = [], 0
        atual.append(linha)
        tam += tb
    if atual:
        partes.append(atual)
    for i, parte in enumerate(partes, 1):
        nome = f"indice-{ano}-parte{i}.jsonl" if len(partes) > 1 else f"indice-{ano}.jsonl"
        (destino_dir / nome).write_text("\n".join(parte) + "\n", encoding="utf-8")
    return len(registros)



def resolver_boletins(destino: Path):
    """M3: liga cada enunciado ao acórdão pela chave do índice.

    Acrescenta key_acordao (KEY do índice ou null) e na_base_enxuta
    (true/false) a cada registro do JSONL e lista os enunciados de
    2021 em diante sem correspondência no relatorio-limpeza.md.
    """
    indice = {}
    for f in sorted(RAIZ.glob("acordaos-tcu/*/indice-*.jsonl")):
        for linha in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(linha)
            chave = (str(r["NUMACORDAO"]), str(r["ANOACORDAO"]),
                     str(r["COLEGIADO"]).lower())
            indice[chave] = r.get("KEY")
    base = set()
    for f in sorted(RAIZ.glob("acordaos-tcu/*/*/*.md")):
        for m in re.finditer(r"^## ACÓRDÃO (?:DE RELAÇÃO )?(\d+)/(\d{4}) "
                             r"ATA .*? - (.+)$",
                             f.read_text(encoding="utf-8"), re.M):
            base.add((m.group(1), m.group(2), m.group(3).strip().lower()))
    caminho = destino / "boletim-jurisprudencia.jsonl"
    registros = [json.loads(l) for l in
                 caminho.read_text(encoding="utf-8").splitlines() if l.strip()]
    sem = []
    for r in registros:
        n, a = r["acordao"].split("/")
        chave = (n, a, str(r.get("colegiado", "")).lower())
        r["key_acordao"] = indice.get(chave)
        r["na_base_enxuta"] = chave in base
        if int(a) >= 2021 and r["key_acordao"] is None:
            sem.append(r)
    caminho.write_text("\n".join(json.dumps(r, ensure_ascii=False)
                                 for r in registros) + "\n",
                       encoding="utf-8")
    rel = destino / "relatorio-limpeza.md"
    texto = rel.read_text(encoding="utf-8") if rel.exists() else ""
    texto = re.split(r"\n## Enunciados sem correspondência.*", texto,
                     flags=re.S)[0].rstrip() + "\n"
    texto += ("\n## Enunciados sem correspondência no índice "
              "(2021 em diante)\n\n")
    if sem:
        texto += "\n".join(
            f"- Acórdão {r['acordao']} — {r.get('colegiado', '')} "
            f"(Boletim {r['boletim']}/{r['ano_boletim']})" for r in sem) + "\n"
    else:
        texto += "Nenhum.\n"
    rel.write_text(texto, encoding="utf-8")
    print(f"boletins resolvidos: {len(registros)} enunciados, "
          f"{len(sem)} sem correspondência (2021+)")


def montar_boletins(saida: Path):
    rel = json.loads((saida / "relatorio.json").read_text(encoding="utf-8"))
    enunciados = rel.get("etapas", {}).get("4_enunciados_limpos", 0)
    if enunciados < 3000:
        raise SystemExit(f"VALIDAÇÃO FALHOU: só {enunciados} enunciados limpos "
                         f"(esperado >= 3000). Nada montado.")
    destino = RAIZ / "boletins-jurisprudencia"
    (destino / "temas").mkdir(parents=True, exist_ok=True)
    for f in (saida / "temas").glob("*.md"):
        shutil.copy(f, destino / "temas" / f.name)
    jsonl = next(saida.glob("boletim-jurisprudencia-*.jsonl"))
    shutil.copy(jsonl, destino / "boletim-jurisprudencia.jsonl")
    indice = next(saida.glob("indice-boletins-*.json"))
    shutil.copy(indice, destino / "indice-boletins.json")
    shutil.copy(saida / "relatorio.md", destino / "relatorio-limpeza.md")
    resolver_boletins(destino)
    print(f"boletins montados: {enunciados} enunciados")


def montar_acordaos(saida: Path, ano: str):
    origem = saida / ano
    rel = json.loads((origem / "relatorio-etapas.json").read_text(encoding="utf-8"))
    plen = rel["plenario"]["selecionados"]
    cam = rel["camaras"]["selecionados"]
    indice_n = rel["etapas"]["1_oficializados"]
    if plen + cam < 1000 or indice_n < 10000:
        raise SystemExit(f"VALIDAÇÃO FALHOU: plenário {plen}, câmaras {cam}, "
                         f"índice {indice_n}. Nada montado.")
    destino = RAIZ / "acordaos-tcu" / ano
    if destino.exists():
        shutil.rmtree(destino)
    n_plen = fatiar_md(origem / "plenario" / f"acordaos-{ano}-plenario-enxuto.md",
                       destino / "plenario", f"acordaos-{ano}-plenario-enxuto")
    n_cam = fatiar_md(origem / "camaras" / f"acordaos-{ano}-camaras-enxuto.md",
                      destino / "camaras", f"acordaos-{ano}-camaras-enxuto")
    n_ind = fatiar_indice(origem / f"indice-{ano}.json", destino, ano)
    shutil.copy(origem / "relatorio-etapas.md", destino / "relatorio-etapas.md")
    assert (n_plen, n_cam, n_ind) == (plen, cam, indice_n), \
        f"contagem fatiada {(n_plen, n_cam, n_ind)} != relatório {(plen, cam, indice_n)}"
    print(f"acórdãos {ano} montados: plenário {n_plen}, câmaras {n_cam}, índice {n_ind}")


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "boletins":
        montar_boletins(Path(sys.argv[2]))
    elif modo == "acordaos":
        montar_acordaos(Path(sys.argv[2]), sys.argv[3])
    else:
        raise SystemExit("uso: montar_pacote.py boletins <saida> | acordaos <saida> <ano>")
