#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera um índice por assunto em JSON para cada manual em manuais/.

Uso (a partir da raiz do repositório):
    python programas/gerar_indice_manuais.py

Para cada manual ``manuais/<nome>.md`` gera ``manuais/<nome>-indice.json``
com as seções detectadas (número, título, nível, linhas inicial/final no
arquivo fonte, palavras-chave, resumo e referências citadas), para a IA
pesquisar primeiro no índice e depois ler só o trecho do manual.

Resumos e palavras-chave são síntese gerada automaticamente (extração das
primeiras frases e dos termos mais frequentes da seção) e NÃO são texto
oficial: citação sempre do trecho do manual. O texto dos manuais não é
alterado. Rodar duas vezes seguidas não altera nada (saída determinística;
a data de geração é a do dia da execução).
"""
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "manuais"

# Manuais oficiais selecionados (erratas.md não é manual, fica fora).
MANUAIS = [
    "manual-tcu-licitacoes-contratos-5ed-v4-2026.md",
    "instrumento-padronizacao-procedimentos-contratacao-agu-mgi-2024.md",
    "instrumento-padronizacao-procedimentos-contratacao-tic-agu-mgi-2024.md",
    "instrumento-padronizacao-procedimentos-contratacao-obras-servicos-engenharia-agu-mgi-2023.md",
]

AVISO = ("Índice de busca gerado automaticamente por "
         "programas/gerar_indice_manuais.py. Resumos e palavras-chave são "
         "síntese automática e NÃO são texto oficial do manual; cite "
         "sempre o trecho do arquivo fonte, lido pelas linhas "
         "linha_inicio–linha_fim da seção.")

STOP = set("""a o e de da do das dos em no na nos nas por pelo pela pelos pelas
para com sem sob sobre entre ao aos à às um uma uns umas que se como mais
menos muito já também ou mas quando onde quem qual quais esse essa isso
este esta isto seu sua seus suas lhe lhes foi são ser está estão era foram
seja sejam ter tem têm tinha há ao ano anos dia dias caso casos forma parte
item itens capítulo seção artigo artigos lei leis nº n.º art arts inciso
incisos parágrafo parágrafos alínea alíneas
""".split())


def limpar_titulo(t):
    t = re.sub(r"<[^>]+>", " ", t)
    t = t.replace("**", "").replace("__", "").strip(" #|")
    return re.sub(r"\s+", " ", t).strip()


def maiusculas(s):
    letras = [c for c in s if c.isalpha()]
    return bool(letras) and sum(c.isupper() for c in letras) / len(letras) > 0.85


def secoes_markdown(linhas):
    """Seções a partir dos títulos markdown (## a #####).

    Ignora o título do documento (#), o sumário e títulos de nível 6
    (caixas de atenção, expediente). Nível = nº de '#' - 1.
    """
    secoes = []
    for i, linha in enumerate(linhas, 1):
        m = re.match(r"^(#{2,5})\s+(.*\S)\s*$", linha)
        if not m:
            continue
        titulo = limpar_titulo(m.group(2))
        if not titulo or titulo.upper() in ("SUMÁRIO", "SUMARIO",
                                            "EXPEDIENTE", "APRESENTAÇÃO"):
            continue
        if titulo.upper().startswith("ATENÇÃO"):
            continue
        num = re.match(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$", titulo)
        # Título de nível 4+ sem numeração costuma ser caixa de destaque
        # ou item de modelo, não seção (ex.: manual de TIC).
        if len(m.group(1)) - 1 >= 4 and not num:
            continue
        secoes.append({
            "numero": num.group(1) if num else None,
            "titulo": titulo,
            "nivel": len(m.group(1)) - 1,
            "linha_inicio": i,
        })
    return secoes


def secoes_texto(linhas):
    """Seções em manual sem títulos markdown: títulos numerados em caixa
    alta no corpo do texto (ex.: '4. ESTUDO TÉCNICO PRELIMINAR',
    '4.1 O QUE É?'), mais subtítulos-pergunta em caixa alta e anexos.

    O sumário interno repete os títulos numerados; o corpo começa na
    última ocorrência do capítulo 1 antes do capítulo 2 do corpo — na
    prática, descartamos tudo até a segunda ocorrência do capítulo 1.
    Rodapés de página ('12 ADVOCACIA-GERAL DA UNIÃO AGU') não casam com
    o padrão numerado com ponto e são ignorados.
    """
    padrao = re.compile(r"^(\d+(?:\.\d+)?)\.?\s+(\S.*)$")
    candidatos = []
    for i, linha in enumerate(linhas, 1):
        s = linha.strip()
        m = padrao.match(s)
        if not m:
            continue
        numero, titulo = m.group(1), m.group(2).strip()
        if len(titulo) < 8 or not maiusculas(titulo) or "|" in titulo:
            continue
        if int(numero.split(".")[0]) > 99:  # código de insumo em tabela
            continue
        if titulo.startswith("ADVOCACIA"):
            continue
        candidatos.append((i, numero, titulo))
    # Corpo: a partir da 2ª ocorrência do capítulo "1" (a 1ª é o sumário).
    inicios = [c for c in candidatos if c[1] == "1"]
    inicio_corpo = inicios[1][0] if len(inicios) > 1 else 1
    secoes = []
    encerrado = False
    for i, numero, titulo in candidatos:
        if i < inicio_corpo:
            continue
        # Depois do capítulo de encerramento vêm anexos e exemplos com
        # numeração própria (orçamentos etc.): não são seções do manual.
        if encerrado:
            continue
        # Título quebrado em duas linhas: junta a continuação em caixa
        # alta da linha seguinte, se ela não for outro título/rodapé.
        j = i  # índice 0-based da linha seguinte
        if j < len(linhas):
            prox = linhas[j].strip()
            if (prox and len(prox) <= 70 and maiusculas(prox)
                    and not padrao.match(prox) and not prox.endswith("?")
                    and not re.match(r"^(O QUE|COMO|QUAIS|QUANTO|ONDE|"
                                     r"QUANDO|POR QUE|É )", prox)
                    and not re.match(r"^\d+\s", prox)):
                titulo = f"{titulo} {prox}"
        secoes.append({
            "numero": numero,
            "titulo": f"{numero}. {titulo}" if "." not in numero
                      else f"{numero} {titulo}",
            "nivel": 1 if "." not in numero else 2,
            "linha_inicio": i,
        })
        if "ENCERRAMENTO" in titulo and "." not in numero:
            encerrado = True
    # Anexos após o encerramento, como seções de nível 1.
    if secoes:
        fim = secoes[-1]["linha_inicio"]
        for i in range(fim, len(linhas)):
            s = linhas[i].strip()
            if re.match(r"^ANEXO\s*[–—-]\s*\S", s) and maiusculas(s):
                secoes.append({"numero": None, "titulo": s, "nivel": 1,
                               "linha_inicio": i + 1})
    # Subtítulos-pergunta sem número (ex.: 'O QUE É?', 'COMO FAZER?'),
    # comuns no manual de obras/engenharia.
    perguntas = re.compile(
        r"^(O QUE|COMO|QUAIS|QUANTO|ONDE|QUANDO|POR QUE|É |MODELO)\b.*\??$")
    existentes = {s["linha_inicio"] for s in secoes}
    extras = []
    for i, linha in enumerate(linhas, 1):
        s = linha.strip()
        if (i >= inicio_corpo and i not in existentes
                and 8 <= len(s) <= 90 and maiusculas(s)
                and perguntas.match(s) and not s.startswith("MODELO DE")):
            extras.append({"numero": None, "titulo": s, "nivel": 2,
                           "linha_inicio": i})
    # Só mantém subtítulo se estiver dentro de um capítulo (antes do
    # encerramento) e não colado no título do capítulo.
    if secoes:
        limite = max(s["linha_inicio"] for s in secoes
                     if "ENCERRAMENTO" in s["titulo"].upper())
        extras = [e for e in extras if e["linha_inicio"] < limite]
    secoes = sorted(secoes + extras, key=lambda s: s["linha_inicio"])
    return secoes


def fechar_linhas(secoes, total_linhas):
    """linha_fim = última linha da seção incluindo subseções (até o
    próximo título de nível igual ou superior)."""
    for idx, s in enumerate(secoes):
        fim = total_linhas
        for outra in secoes[idx + 1:]:
            if outra["nivel"] <= s["nivel"]:
                fim = outra["linha_inicio"] - 1
                break
        s["linha_fim"] = fim
    return secoes


def texto_limpo(linhas, inicio, fim, limite=4000):
    partes = []
    for linha in linhas[inicio - 1:fim]:
        s = linha.strip().strip("#|*> ").replace("**", "")
        if not s or s.startswith("```") or set(s) <= set("-=| "):
            continue
        if re.match(r"^\d*\s*ADVOCACIA-GERAL DA UNIÃO", s):
            continue
        partes.append(s)
        if sum(len(p) for p in partes) > limite:
            break
    return " ".join(partes)


def resumo(linhas, secao, proxima_linha):
    fim = min(secao["linha_fim"], proxima_linha - 1) \
        if proxima_linha else secao["linha_fim"]
    texto = texto_limpo(linhas, secao["linha_inicio"] + 1, fim)
    if len(texto) < 80:  # capítulo colado na 1ª subseção: usa a subárvore
        texto = texto_limpo(linhas, secao["linha_inicio"] + 1,
                            secao["linha_fim"])
    texto = re.sub(r"\s+", " ", texto).strip()
    if not texto:
        return ""
    frases = re.split(r"(?<=[.!?])\s+", texto)
    r = frases[0]
    if len(r) < 120 and len(frases) > 1:
        r = f"{r} {frases[1]}"
    return r[:280].rsplit(" ", 1)[0] + ("…" if len(r) > 280 else "")


def palavras_chave(linhas, secao, proxima_linha):
    fim = min(secao["linha_fim"], proxima_linha - 1) \
        if proxima_linha else secao["linha_fim"]
    texto = texto_limpo(linhas, secao["linha_inicio"], fim, limite=20000)
    titulo = secao["titulo"].lower()
    palavras = [p for p in re.findall(r"[a-zà-ÿ][a-zà-ÿ\-]{3,}", texto.lower())
                if p not in STOP]
    freq = Counter(palavras)
    chaves = []
    for p in re.findall(r"[a-zà-ÿ][a-zà-ÿ\-]{3,}", titulo):
        if p not in STOP and p not in chaves:
            chaves.append(p)
    for p, _ in freq.most_common(30):
        if p not in chaves:
            chaves.append(p)
        if len(chaves) >= 8:
            break
    return chaves[:8]


def referencias(linhas, secao):
    texto = "\n".join(linhas[secao["linha_inicio"] - 1:secao["linha_fim"]])
    # Artigos da Lei nº 14.133/2021: "art. N" perto de "14.133" ou de
    # "da Lei", ou transcrição começando a linha ("Art. N. [...]").
    arts = set()
    for m in re.finditer(r"\bart(?:igo)?\.?\s*(\d{1,3})\s*[º°]?\b",
                         texto, re.I):
        janela = texto[max(0, m.start() - 90):m.end() + 90]
        if "14.133" in janela or re.search(r"\bda Lei\b", janela):
            arts.add(int(m.group(1)))
    arts |= {int(n) for n in re.findall(r"(?m)^Art\.\s*(\d{1,3})\.", texto)}
    arts = sorted(n for n in arts if n <= 194)  # Lei nº 14.133/2021 tem 194 artigos
    acordaos = sorted(set(re.findall(
        r"[Aa]córdão\s+(?:n[º°.]?\s*)?([\d.]+/\d{4})"
        r"(?:\s*[-–]\s*(Plenário|Primeira Câmara|Segunda Câmara))?", texto)))
    return {
        "artigos_citados": [f"art. {n}" for n in arts[:40]],
        "acordaos_tcu_citados": [
            f"Acórdão {n}" + (f" - {c}" if c else "")
            for n, c in acordaos[:40]],
    }


def gerar(nome):
    fonte = PASTA / nome
    linhas = fonte.read_text(encoding="utf-8", errors="replace").splitlines()
    titulos_md = sum(1 for l in linhas if re.match(r"^#{2,5}\s", l))
    if titulos_md >= 20:
        secoes, metodo = secoes_markdown(linhas), "titulos-markdown"
    else:
        secoes, metodo = secoes_texto(linhas), "titulos-numerados-caixa-alta"
    secoes = fechar_linhas(secoes, len(linhas))
    for idx, s in enumerate(secoes):
        prox = secoes[idx + 1]["linha_inicio"] if idx + 1 < len(secoes) else None
        s["palavras_chave"] = palavras_chave(linhas, s, prox)
        s["resumo"] = resumo(linhas, s, prox)
        s["referencias"] = referencias(linhas, s)
    titulo_doc = next((limpar_titulo(l) for l in linhas
                       if l.startswith("# ")), nome)
    indice = {
        "manual": titulo_doc,
        "arquivo_fonte": f"manuais/{nome}",
        "linhas_fonte": len(linhas),
        "data_geracao": date.today().isoformat(),
        "gerador": "programas/gerar_indice_manuais.py",
        "metodo_deteccao": metodo,
        "aviso": AVISO,
        "total_secoes": len(secoes),
        "secoes": secoes,
    }
    destino = PASTA / (fonte.stem + "-indice.json")
    destino.write_text(json.dumps(indice, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
    print(f"{destino.name}: {len(secoes)} seções ({metodo}), "
          f"{destino.stat().st_size} bytes")
    return destino


def main():
    for nome in MANUAIS:
        gerar(nome)


if __name__ == "__main__":
    main()
