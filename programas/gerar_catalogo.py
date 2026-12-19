#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera catalogo.json (raiz) e o bloco "Estado atual" do README.

Uso (a partir da raiz do repositório):
    python programas/gerar_catalogo.py

O catálogo é o mapa legível por programa do repositório: normas com
id curto/caminho/ementa/fonte, arquivos de acórdãos com faixa de
números e datas, boletins e manuais. Rodar duas vezes seguidas não
altera nada (saída determinística, sem carimbo de data/hora).
"""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTAS_NORMAS = ["leis", "leis-complementares", "decretos",
                 "instrucoes-normativas"]


def ler_yaml(caminho):
    texto = caminho.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\n(.*?)\n---", texto, re.S)
    dados = {}
    if not m:
        return dados
    for linha in m.group(1).splitlines():
        mm = re.match(r"^(\w+):\s*(.*)$", linha)
        if mm:
            v = mm.group(2).strip().strip('"')
            dados[mm.group(1)] = (v == "true") if v in ("true", "false") else v
    return dados


def eh_revogada(valor):
    """Só valor afirmativo explícito marca revogada.

    `null`, vazio, `false` e equivalentes ("None", "0", "~") significam
    NÃO revogada. Sem isso, o texto "null" do cabeçalho virava
    bool("null") == True e a norma vigente era gravada como revogada
    (caso da IN 94/2022 e da IN 11/2023, corrigido em 19/12/2026).
    """
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return False
    return str(valor).strip().strip('"').lower() in (
        "true", "sim", "1", "yes")


def id_curto(caminho, yaml):
    nome = caminho.stem
    m = re.match(r"(lei|dec|in|lc)-(\d+)-(\d{4})", nome)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    return nome


def catalogar_normas():
    normas = []
    for pasta in PASTAS_NORMAS:
        for f in sorted((RAIZ / pasta).glob("*.md")):
            y = ler_yaml(f)
            if not y.get("titulo"):
                continue  # arquivo auxiliar (ex.: valores-vigentes.md)
            ano = str(y.get("data", ""))[:4]
            normas.append({
                "id": id_curto(f, y),
                "caminho": f.relative_to(RAIZ).as_posix(),
                "tipo": y.get("tipo", ""),
                "numero": y.get("numero", ""),
                "ano": int(ano) if ano.isdigit() else None,
                "titulo": y.get("titulo", ""),
                "ementa": y.get("ementa", ""),
                "revogada": eh_revogada(y.get("revogada", False)),
                "fonte": y.get("fonte", ""),
                "baixado_em": y.get("baixado_em", ""),
            })
    return normas


def catalogar_acordaos():
    arquivos = []
    total = 0
    for f in sorted(RAIZ.glob("acordaos-tcu/*/*/*.md")):
        texto = f.read_text(encoding="utf-8", errors="replace")
        nums = [int(n) for n in re.findall(
            r"^## ACÓRDÃO (?:DE RELAÇÃO )?(\d+)/\d{4} ", texto, re.M)]
        datas = re.findall(r"^- \*\*Data da sessão:\*\* (\d{2}/\d{2}/\d{4})",
                           texto, re.M)
        datas_iso = sorted(f"{d[6:]}-{d[3:5]}-{d[:2]}" for d in datas)
        total += len(nums)
        arquivos.append({
            "caminho": f.relative_to(RAIZ).as_posix(),
            "ano": int(f.parent.parent.name),
            "colegiado": f.parent.name,
            "quantidade": len(nums),
            "menor_numero": min(nums) if nums else None,
            "maior_numero": max(nums) if nums else None,
            "primeira_sessao": datas_iso[0] if datas_iso else None,
            "ultima_sessao": datas_iso[-1] if datas_iso else None,
        })
    indice_total = 0
    for f in sorted(RAIZ.glob("acordaos-tcu/*/indice-*.jsonl")):
        with f.open(encoding="utf-8") as fh:
            indice_total += sum(1 for _ in fh)
    return arquivos, total, indice_total


def catalogar_boletins():
    caminho = RAIZ / "boletins-jurisprudencia" / "boletim-jurisprudencia.jsonl"
    registros = [json.loads(l) for l in
                 caminho.read_text(encoding="utf-8").splitlines() if l.strip()]
    chaves = sorted((r["ano_boletim"], r["boletim"]) for r in registros)
    return {
        "caminho": caminho.relative_to(RAIZ).as_posix(),
        "enunciados": len(registros),
        "primeiro_boletim": f"{chaves[0][1]}/{chaves[0][0]}",
        "ultimo_boletim": f"{chaves[-1][1]}/{chaves[-1][0]}",
    }


def main():
    normas = catalogar_normas()
    acordaos, total_acordaos, indice_total = catalogar_acordaos()
    boletins = catalogar_boletins()
    manuais = sorted(p.relative_to(RAIZ).as_posix()
                     for p in (RAIZ / "manuais").glob("*.md")
                     if p.name != "erratas.md")
    todos = [p for p in RAIZ.rglob("*")
             if p.is_file() and ".git" not in p.parts]
    # catalogo.json entra na contagem mesmo antes de existir
    n_arquivos = len(todos) + (0 if (RAIZ / "catalogo.json").exists() else 1)
    tamanho_mb = round(sum(p.stat().st_size for p in todos) / 1e6)
    catalogo = {
        "normas": normas,
        "acordaos": {
            "total_base_enxuta": total_acordaos,
            "total_indice": indice_total,
            "arquivos": acordaos,
        },
        "boletins": boletins,
        "manuais": manuais,
        "totais": {"arquivos": n_arquivos, "tamanho_mb_aprox": tamanho_mb},
    }
    (RAIZ / "catalogo.json").write_text(
        json.dumps(catalogo, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")

    anos = sorted({a["ano"] for a in acordaos})
    mil = lambda n: f"{n:,}".replace(",", ".")
    estado = (
        f"**Estado atual: {len(normas)} normas, acórdãos do TCU "
        f"{anos[0]}-{anos[-1]} limpos ({mil(total_acordaos)} na base enxuta, "
        f"+ índice completo de {mil(indice_total)} oficializados), "
        f"Boletins de Jurisprudência do TCU até o "
        f"{boletins['ultimo_boletim']} ({mil(boletins['enunciados'])} "
        f"enunciados limpos) e {len(manuais)} manuais oficiais, "
        f"~{tamanho_mb} MB, {n_arquivos} arquivos** (contagem de todos "
        f"os arquivos do repositório, incluindo programas e workflows; "
        f"bloco gerado por `programas/gerar_catalogo.py`, mapa completo "
        f"em `catalogo.json`)."
    )
    readme = RAIZ / "README.md"
    texto = readme.read_text(encoding="utf-8")
    bloco = f"<!-- estado:inicio -->\n{estado}\n<!-- estado:fim -->"
    if "<!-- estado:inicio -->" in texto:
        texto = re.sub(r"<!-- estado:inicio -->.*?<!-- estado:fim -->",
                       bloco, texto, flags=re.S)
    else:
        texto = re.sub(r"^\*\*Estado atual:.*$", bloco, texto,
                       count=1, flags=re.M)
    readme.write_text(texto, encoding="utf-8")
    print(f"catalogo.json: {len(normas)} normas, {len(acordaos)} arquivos "
          f"de acórdãos ({total_acordaos} acórdãos, índice {indice_total}), "
          f"{boletins['enunciados']} enunciados, {n_arquivos} arquivos")


if __name__ == "__main__":
    main()
