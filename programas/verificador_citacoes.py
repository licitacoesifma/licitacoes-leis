#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificador de citações — base licitacoes-leis (somente leitura).

Recebe um texto (ETP, TR, minuta, parecer) e confere cada citação contra
a base deste repositório, na ordem catálogo -> boletins -> índice ->
acórdão enxuto. Não altera nenhum arquivo da base e não usa rede.

Uso:
    python verificador_citacoes.py documento.md
    python verificador_citacoes.py documento.md --json
    cat documento.md | python verificador_citacoes.py -
    python verificador_citacoes.py documento.md --base /caminho/do/repo

Código de saída: 0 = nenhuma citação bloqueante; 1 = há citação com
status bloqueante; 2 = erro de uso/leitura.

Status (sete; desenho aprovado pelo mantenedor em 19/12/2026, com o
status de decisão acrescentado no mesmo dia):
    confere                                fonte localizada e tema compatível
    vigente                                norma localizada, vigente na base
    existe, mas não trata disso            fonte existe, tema incompatível [bloqueia]
    não encontrado                         citação não localizada na base [bloqueia]
    existe no índice, fora da base enxuta  acórdão real do TCU fora do corte
                                           do enxuto (ex.: tomada de contas
                                           especial — TCE) — sinaliza, não bloqueia
    outro tribunal, fora do escopo         Tribunal de Contas do Estado, STF,
                                           STJ, parecer da AGU — sinaliza, não
                                           acusa invenção, não bloqueia
    decisão do TCU, fora da base de        "Decisão N/AAAA-Colegiado" do TCU:
    acórdãos — conferir na fonte oficial   a base é de acórdãos 2021-2026, não
                                           de decisões — sinaliza para
                                           conferência na fonte oficial, não
                                           acusa invenção, não bloqueia

Regras da base respeitadas aqui:
    - Acórdãos conferidos são do TCU. "TCE" nesta base é tomada de contas
      especial, tipo de processo do próprio TCU, fora da base enxuta mas
      presente no índice completo: acórdão real desse tipo nunca recebe
      "não encontrado".
    - Só norma vigente: norma marcada revogada no catálogo, ou ausente do
      acervo vigente, recebe "não encontrado" com o motivo no detalhe.
    - Texto oficial intocado: este programa só lê.

Critério temático ("existe, mas não trata disso"), conservador e barato:
    Compara as palavras de conteúdo (sem acento, 5+ letras, fora de uma
    lista curta de palavras vazias) da frase que contém a citação com o
    sumário do acórdão enxuto, o enunciado do boletim ou o texto do
    artigo citado. Só acusa incompatibilidade quando a frase tem 5 ou
    mais palavras de conteúdo e NENHUMA aparece na fonte. Havendo alguma
    palavra em comum, não acusa; com poucas palavras em comum, marca
    "revisar_tema" no relatório para conferência humana/da IA. Use
    --sem-tema para desligar a checagem temática.

Limitações honestas:
    - A base de acórdãos cobre 2021-2026. Acórdão do TCU anterior citado
      em boletim é reconhecido pelo boletim; fora isso, cai em
      "não encontrado" com esse aviso no detalhe — confira na fonte
      oficial antes de concluir que é invenção.
    - A extração é por expressões regulares: citação fora dos formatos
      usuais (ex.: "art. 75" sem dizer de qual lei) não é extraída.
      "Decisão N/AAAA-Colegiado" do TCU (ex.: Decisão 215/1999-Plenário)
      é reconhecida e sinalizada sem bloquear (status próprio, desde
      19/12/2026), mas a base não confirma decisões: quando a decisão
      aparece citada num enunciado de boletim, o detalhe diz em qual;
      fora isso, a conferência é na fonte oficial do TCU. Para não
      capturar a palavra comum "decisão", a extração exige número/ano
      acompanhado de colegiado (Plenário/Câmara) ou de "TCU".
    - A checagem temática é lexical, não semântica: ela pega o erro
      grosseiro (citar acórdão de outro assunto), não valida a tese.
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

CONFERE = "confere"
VIGENTE = "vigente"
NAO_TRATA = "existe, mas não trata disso"
NAO_ENCONTRADO = "não encontrado"
FORA_ENXUTA = "existe no índice, fora da base enxuta"
FORA_ESCOPO = "outro tribunal, fora do escopo"
DECISAO_FORA_BASE = "decisão do TCU, fora da base de acórdãos — conferir na fonte oficial"
BLOQUEANTES = {NAO_TRATA, NAO_ENCONTRADO}

PALAVRAS_VAZIAS = {
    "sobre", "entre", "quando", "tambem", "ainda", "assim", "dessa",
    "deste", "desta", "nesse", "nessa", "neste", "nesta", "pelos",
    "pelas", "para", "como", "mais", "menos", "muito", "deve", "devem",
    "sendo", "foram", "serao", "acordao", "acordaos", "tribunal",
    "contas", "uniao", "plenario", "camara", "artigo", "inciso",
    "licitacao", "licitacoes", "contrato", "contratos", "contratacao",
    "administracao", "publica", "publico", "federal", "conforme",
    "termos", "disposto", "previsto", "citado", "citada", "referido",
    "medida", "autoriza", "decorrente", "justifica", "determina",
    "entendimento", "decisao", "processo", "responsavel",
}


def sem_acento(texto):
    return "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    ).lower()


def palavras_conteudo(texto):
    return {
        p for p in re.findall(r"[a-z]{5,}", sem_acento(texto))
        if p not in PALAVRAS_VAZIAS
    }


def colegiado_canonico(texto):
    t = sem_acento(texto or "")
    if "plenario" in t:
        return "Plenário"
    if "primeira" in t or "1a" in t or "1ª" in (texto or ""):
        return "Primeira Câmara"
    if "segunda" in t or "2a" in t or "2ª" in (texto or ""):
        return "Segunda Câmara"
    return None


# ---------------------------------------------------------------- extração

RE_OUTRO_TRIBUNAL = re.compile(
    r"(Tribunal\s+de\s+Contas\s+do\s+Estado(?:\s+d[eo]\s+\w+)?"
    r"|TCE\s*/\s*[A-Z]{2}\b"
    r"|Supremo\s+Tribunal\s+Federal|\bSTF\b"
    r"|Superior\s+Tribunal\s+de\s+Justi[çc]a|\bSTJ\b"
    r"|parecer(?:es)?\s+d[ae]\s+(?:AGU|Advocacia-Geral\s+da\s+Uni[ãa]o)"
    r"|Advocacia-Geral\s+da\s+Uni[ãa]o\s*\(AGU\))",
    re.IGNORECASE,
)
RE_ACORDAO = re.compile(
    r"[Aa]c[óo]rd[ãa]o\s+(?:n[ºo°.]?\s*)?(\d{1,6})\s*/\s*(\d{4})"
    r"(?:\s*(?:[-–—,]|do|da|de)\s*(?:TCU\s*[-–—,]?\s*)?"
    r"(Plen[áa]rio|Primeira\s+C[âa]mara|Segunda\s+C[âa]mara|1[ªa]\s*C[âa]mara|2[ªa]\s*C[âa]mara))?",
)
# "Decisão N/AAAA-Colegiado" do TCU. Exige número/ano acompanhado de
# colegiado ou de "TCU", para a palavra comum "decisão" em texto corrido
# (ex.: "a decisão 12/2026 da comissão") não virar citação.
RE_DECISAO = re.compile(
    r"[Dd]ecis[ãa]o\s+(?:do\s+TCU\s+)?(?:n[ºo°.]?\s*)?(\d{1,6})\s*/\s*(\d{4})"
    r"(?:\s*(?:[-–—,]|do|da|de)\s*(?:TCU\s*[-–—,]?\s*)?"
    r"(Plen[áa]rio|Primeira\s+C[âa]mara|Segunda\s+C[âa]mara|1[ªa]\s*C[âa]mara|2[ªa]\s*C[âa]mara)"
    r"|\s*(?:[-–—,]\s*)?(?:do\s+|da\s+)?TCU\b)",
)
RE_BOLETIM = re.compile(
    r"[Bb]oletim\s+de\s+Jurisprud[êe]ncia\s+(?:n[ºo°.]?\s*)?(\d{1,4})\s*/\s*(\d{4})"
)
RE_LEI_ARTIGO = re.compile(
    r"art(?:igo)?\.?\s*(\d{1,3})[ºo°]?"
    r"(?:\s*,\s*(?:inciso\s+)?([IVXLCDM]{1,6}|\d{1,2}[ºo°]?))?"
    r"[^.\n]{0,40}?\bLei\s+(?:Complementar\s+)?(?:n[ºo°.]?\s*)?([\d.]+)\s*/\s*(\d{4})",
    re.IGNORECASE,
)
RE_LEI = re.compile(
    r"\bLei\s+(Complementar\s+)?(?:n[ºo°.]?\s*)?([\d.]+)\s*/\s*(\d{4})",
    re.IGNORECASE,
)
RE_DECRETO = re.compile(
    r"\bDecreto\s+(?:n[ºo°.]?\s*)?([\d.]+)\s*/\s*(\d{4})", re.IGNORECASE
)
RE_IN = re.compile(
    r"\b(?:Instru[çc][ãa]o\s+Normativa|IN)\s+"
    r"(?:[A-Z]{2,}(?:/[A-Z]{2,})?\s+)?(?:n[ºo°.]?\s*)?(\d{1,4})\s*/\s*(\d{4})",
    re.IGNORECASE,
)


def frase_do_contexto(texto, inicio, fim):
    """Frase (ou linha) que contém a citação, para a checagem temática."""
    ini = max(texto.rfind(".", 0, inicio), texto.rfind("\n", 0, inicio)) + 1
    candidatos = [p for p in (texto.find(".", fim), texto.find("\n", fim)) if p != -1]
    fim_frase = min(candidatos) if candidatos else len(texto)
    return texto[ini:fim_frase].strip()


def extrair_citacoes(texto):
    citacoes = []
    ocupados = []

    def livre(ini, fim):
        return all(fim <= a or ini >= b for a, b in ocupados)

    def registrar(tipo, m, dados):
        ini, fim = m.span()
        if not livre(ini, fim):
            return
        ocupados.append((ini, fim))
        citacoes.append({
            "tipo": tipo,
            "citacao": m.group(0).strip(),
            "linha": texto.count("\n", 0, ini) + 1,
            "contexto": frase_do_contexto(texto, ini, fim),
            **dados,
        })

    # Outro tribunal primeiro: "Acórdão 123/2024 do TCE/MA" é fora do escopo,
    # não acórdão do TCU. A janela olha a frase inteira da citação.
    for m in RE_ACORDAO.finditer(texto):
        frase = frase_do_contexto(texto, *m.span())
        outro = RE_OUTRO_TRIBUNAL.search(frase)
        if outro:
            registrar("outro_tribunal", m, {"fonte": "acórdão de outro tribunal"})
            # Ocupa também a menção ao tribunal na mesma frase, para a
            # mesma citação não ser contada duas vezes.
            ini_frase = texto.find(frase, max(0, m.start() - len(frase)))
            if ini_frase != -1:
                ocupados.append((ini_frase + outro.start(),
                                 ini_frase + outro.end()))
    for m in RE_OUTRO_TRIBUNAL.finditer(texto):
        registrar("outro_tribunal", m, {"fonte": m.group(0)})
    for m in RE_ACORDAO.finditer(texto):
        registrar("acordao_tcu", m, {
            "numero": int(m.group(1)), "ano": int(m.group(2)),
            "colegiado": colegiado_canonico(m.group(3)),
        })
    for m in RE_DECISAO.finditer(texto):
        registrar("decisao_tcu", m, {
            "numero": int(m.group(1)), "ano": int(m.group(2)),
            "colegiado": colegiado_canonico(m.group(3)),
        })
    for m in RE_BOLETIM.finditer(texto):
        registrar("boletim", m, {"numero": int(m.group(1)), "ano": int(m.group(2))})
    for m in RE_LEI_ARTIGO.finditer(texto):
        registrar("lei_artigo", m, {
            "artigo": int(m.group(1)), "inciso": m.group(2),
            "numero": m.group(3).replace(".", ""), "ano": int(m.group(4)),
        })
    for m in RE_LEI.finditer(texto):
        registrar("lei", m, {
            "complementar": bool(m.group(1)),
            "numero": m.group(2).replace(".", ""), "ano": int(m.group(3)),
        })
    for m in RE_DECRETO.finditer(texto):
        registrar("decreto", m, {
            "numero": m.group(1).replace(".", ""), "ano": int(m.group(2)),
        })
    for m in RE_IN.finditer(texto):
        registrar("in", m, {"numero": str(int(m.group(1))), "ano": int(m.group(2))})

    citacoes.sort(key=lambda c: c["linha"])
    return citacoes


# ------------------------------------------------------------------- base

class Base:
    """Leitura preguiçosa da base; só carrega o que a citação pede."""

    def __init__(self, raiz):
        self.raiz = Path(raiz)
        self._normas = None
        self._boletins = None
        self._indices = {}
        self._enxutos = {}

    def normas(self):
        if self._normas is None:
            catalogo = json.loads(
                (self.raiz / "catalogo.json").read_text(encoding="utf-8"))
            self._normas = catalogo.get("normas", [])
        return self._normas

    def achar_norma(self, tipo, numero, ano):
        """tipo: 'lei', 'lei_complementar', 'decreto' ou 'in'."""
        for n in self.normas():
            caminho = n.get("caminho", "")
            num_catalogo = str(n.get("numero") or "").split("/")[0].replace(".", "")
            ano_catalogo = n.get("ano")
            # Parte das INs está sem numero/ano no catálogo: o caminho
            # (in-58-2022-etp.md) carrega os dois.
            m = re.search(r"(?:in|dec|lei|lc)-0*(\d+)-(\d{4})", caminho)
            if m and (not num_catalogo or not ano_catalogo):
                num_catalogo, ano_catalogo = m.group(1), int(m.group(2))
            if num_catalogo.lstrip("0") != str(numero).lstrip("0"):
                continue
            if ano_catalogo != ano:
                continue
            tipo_catalogo = sem_acento(n.get("tipo") or caminho)
            if tipo == "in" and "instru" not in tipo_catalogo \
                    and "instrucoes-normativas" not in caminho:
                continue
            if tipo == "decreto" and "decreto" not in tipo_catalogo \
                    and not caminho.startswith("decretos/"):
                continue
            if tipo.startswith("lei") and not (
                    caminho.startswith("leis") or "lei" in tipo_catalogo):
                continue
            return n
        return None

    def boletins(self):
        if self._boletins is None:
            caminho = self.raiz / "boletins-jurisprudencia" / "boletim-jurisprudencia.jsonl"
            self._boletins = [
                json.loads(linha)
                for linha in caminho.read_text(encoding="utf-8").splitlines()
                if linha.strip()
            ]
        return self._boletins

    def indice_do_ano(self, ano):
        if ano not in self._indices:
            registros = []
            pasta = self.raiz / "acordaos-tcu" / str(ano)
            for arquivo in sorted(pasta.glob("indice-*.jsonl")):
                for linha in arquivo.read_text(encoding="utf-8").splitlines():
                    if linha.strip():
                        registros.append(json.loads(linha))
            self._indices[ano] = registros
        return self._indices[ano]

    def enxutos_do_ano(self, ano):
        """Mapa (numero, colegiado) -> sumário, lido dos cabeçalhos enxutos."""
        if ano not in self._enxutos:
            mapa = {}
            pasta = self.raiz / "acordaos-tcu" / str(ano)
            padrao = re.compile(
                r"^## AC[ÓO]RD[ÃA]O (?:DE RELA[ÇC][ÃA]O )?(\d+)/(\d{4})"
                r"(?: ATA [\d/]+)? - (.+)$", re.MULTILINE)
            for arquivo in sorted(pasta.glob("*/*.md")):
                texto = arquivo.read_text(encoding="utf-8", errors="replace")
                achados = list(padrao.finditer(texto))
                for i, m in enumerate(achados):
                    if int(m.group(2)) != ano:
                        continue
                    colegiado = colegiado_canonico(m.group(3))
                    fim = achados[i + 1].start() if i + 1 < len(achados) else len(texto)
                    bloco = texto[m.end():fim]
                    sumario = ""
                    ms = re.search(r"### Sum[áa]rio\s*(.*?)(?=\n### |\Z)",
                                   bloco, re.DOTALL)
                    if ms:
                        sumario = ms.group(1).strip()
                    mapa[(int(m.group(1)), colegiado)] = {
                        "sumario": sumario, "arquivo": str(arquivo.relative_to(self.raiz)),
                    }
            self._enxutos[ano] = mapa
        return self._enxutos[ano]

    def texto_norma(self, norma):
        return (self.raiz / norma["caminho"]).read_text(
            encoding="utf-8", errors="replace")


# -------------------------------------------------------------- conferência

def checar_tema(citacao, fonte_texto, resultado, sem_tema):
    """Aplica o critério temático conservador descrito no cabeçalho."""
    if sem_tema or not fonte_texto:
        return resultado
    contexto = citacao["contexto"].replace(citacao["citacao"], " ")
    palavras = palavras_conteudo(contexto)
    if len(palavras) < 5:
        return resultado
    comuns = palavras & palavras_conteudo(fonte_texto)
    resultado["palavras_em_comum"] = sorted(comuns)
    if not comuns:
        resultado["status"] = NAO_TRATA
        resultado["detalhe"] += (
            " Nenhuma palavra de conteúdo da frase citada aparece no "
            "sumário/enunciado/artigo da fonte — confira se a citação "
            "fundamenta mesmo essa afirmação.")
    elif len(comuns) <= 2:
        resultado["revisar_tema"] = True
    return resultado


def conferir_acordao(base, cit, sem_tema):
    numero, ano, colegiado = cit["numero"], cit["ano"], cit["colegiado"]
    rotulo = f"Acórdão {numero}/{ano}" + (f" - {colegiado}" if colegiado else "")
    registros = [r for r in base.indice_do_ano(ano)
                 if str(r.get("NUMACORDAO")) == str(numero)]
    if colegiado:
        certos = [r for r in registros
                  if colegiado_canonico(r.get("COLEGIADO")) == colegiado]
        if registros and not certos:
            existentes = ", ".join(sorted({
                f"{numero}/{ano} - {colegiado_canonico(r.get('COLEGIADO'))}"
                for r in registros}))
            return {"status": NAO_ENCONTRADO,
                    "detalhe": f"{rotulo} não existe assim no índice do TCU; "
                               f"existe {existentes}. Colegiado provavelmente trocado."}
        registros = certos or registros
    if not registros:
        # Fora do período do índice, o boletim ainda pode reconhecer.
        citados = [b for b in base.boletins()
                   if b.get("acordao") == f"{numero}/{ano}"
                   and (not colegiado
                        or colegiado_canonico(b.get("colegiado")) == colegiado)]
        if citados:
            b = citados[0]
            return checar_tema(cit, b.get("enunciado", ""), {
                "status": FORA_ENXUTA,
                "detalhe": f"{rotulo} é citado no Boletim de Jurisprudência "
                           f"{b['boletim']}/{b['ano_boletim']} (enunciado), mas "
                           f"não está na base enxuta nem no índice "
                           f"(período da base: 2021-2026). Sinalizado, sem bloquear.",
                "fonte": "boletins-jurisprudencia/boletim-jurisprudencia.jsonl",
            }, sem_tema)
        outros_anos = []
        for outro in range(2021, 2027):
            if outro != ano and any(
                    str(r.get("NUMACORDAO")) == str(numero)
                    for r in base.indice_do_ano(outro)):
                outros_anos.append(outro)
        detalhe = f"{rotulo} não localizado no índice do TCU da base."
        if outros_anos:
            detalhe += (f" Existe acórdão {numero} em "
                        f"{', '.join(map(str, outros_anos))} — ano provavelmente trocado.")
        if not 2021 <= ano <= 2026:
            detalhe += (" A base cobre 2021-2026; confira na fonte oficial "
                        "do TCU antes de concluir que é invenção.")
        return {"status": NAO_ENCONTRADO, "detalhe": detalhe}

    registro = registros[0]
    colegiado_real = colegiado_canonico(registro.get("COLEGIADO"))
    enxuto = base.enxutos_do_ano(ano).get((numero, colegiado_real))
    enunciados = [b for b in base.boletins()
                  if b.get("key_acordao") == registro.get("KEY")]
    fonte_tema = (enxuto or {}).get("sumario") or registro.get("SUMARIO") or ""
    if enunciados:
        fonte_tema += " " + enunciados[0].get("enunciado", "")
    if enxuto:
        detalhe = (f"{rotulo} localizado na base enxuta "
                   f"({registro.get('TIPOPROCESSO', 'tipo não informado')}, "
                   f"sessão {registro.get('DATASESSAO', '?')}).")
        return checar_tema(cit, fonte_tema, {
            "status": CONFERE, "detalhe": detalhe, "fonte": enxuto["arquivo"],
        }, sem_tema)
    tipo = registro.get("TIPOPROCESSO", "tipo não informado")
    detalhe = (f"{rotulo} existe no índice do TCU ({tipo}, sessão "
               f"{registro.get('DATASESSAO', '?')}), mas fora da base enxuta "
               f"pelo corte de tipos/período — sinalizado, sem bloquear.")
    if "TOMADA DE CONTAS ESPECIAL" in tipo.upper():
        detalhe += (" É tomada de contas especial (TCE), fora do enxuto por "
                    "decisão do mantenedor; para fundamentar, busque o voto "
                    "na fonte oficial.")
    return checar_tema(cit, fonte_tema, {
        "status": FORA_ENXUTA, "detalhe": detalhe,
        "fonte": f"acordaos-tcu/{ano}/indice-{ano}-parte*.jsonl",
    }, sem_tema)


def conferir_norma(base, cit, sem_tema):
    tipo = cit["tipo"]
    rotulo_tipo = {"lei": "Lei", "lei_artigo": "Lei",
                   "decreto": "Decreto", "in": "Instrução Normativa"}[tipo]
    if cit.get("complementar"):
        rotulo_tipo = "Lei Complementar"
    rotulo = f"{rotulo_tipo} nº {cit['numero']}/{cit['ano']}"
    norma = base.achar_norma(
        "lei_complementar" if cit.get("complementar") else tipo,
        cit["numero"], cit["ano"])
    if norma is None:
        return {"status": NAO_ENCONTRADO,
                "detalhe": f"{rotulo} não consta no acervo vigente da base "
                           f"(catálogo de normas). Se for norma revogada ou "
                           f"fora do recorte, não fundamenta artefato novo."}
    if norma.get("revogada"):
        return {"status": NAO_ENCONTRADO,
                "detalhe": f"{rotulo} consta no catálogo como REVOGADA "
                           f"({norma['caminho']}); não é norma vigente.",
                "fonte": norma["caminho"]}
    if tipo == "lei_artigo":
        texto = base.texto_norma(norma)
        m = re.search(rf"^Art\. {cit['artigo']}[ºo°]?\b.*?(?=^Art\. \d|\Z)",
                      texto, re.MULTILINE | re.DOTALL)
        if not m or m.group(0).strip().startswith("~~"):
            return {"status": NAO_ENCONTRADO,
                    "detalhe": f"Art. {cit['artigo']} não localizado no texto "
                               f"vigente de {rotulo} ({norma['caminho']}).",
                    "fonte": norma["caminho"]}
        return checar_tema(cit, m.group(0), {
            "status": VIGENTE,
            "detalhe": f"Art. {cit['artigo']} de {rotulo} localizado no "
                       f"texto vigente da base.",
            "fonte": norma["caminho"],
        }, sem_tema)
    return {"status": VIGENTE,
            "detalhe": f"{rotulo} localizada no acervo vigente "
                       f"({norma.get('ementa', '').strip()})",
            "fonte": norma["caminho"]}


def conferir_decisao(base, cit, sem_tema):
    """Decisão do TCU: a base é de acórdãos 2021-2026, não de decisões.

    Nunca "não encontrado" (acusaria invenção sem prova) e nunca
    bloqueia: sinaliza para conferência na fonte oficial. Se a decisão
    aparece citada num enunciado de boletim da base, o detalhe aponta
    o boletim — é a confirmação parcial que a base permite.
    """
    numero, ano, colegiado = cit["numero"], cit["ano"], cit["colegiado"]
    rotulo = f"Decisão {numero}/{ano}" + (f" - {colegiado}" if colegiado else "")
    padrao = re.compile(
        rf"[Dd]ecis[ãa]o\s+(?:n[ºo°.]?\s*)?{numero}\s*/\s*{ano}\b")
    citados = [b for b in base.boletins()
               if padrao.search(b.get("enunciado") or "")]
    detalhe = (f"{rotulo} é decisão do TCU; esta base guarda acórdãos "
               f"2021-2026, não decisões, então ela não confirma nem "
               f"refuta a citação. Sinalizado, sem bloquear: confira "
               f"número, ano, colegiado e tese na fonte oficial do TCU.")
    resultado = {"status": DECISAO_FORA_BASE, "detalhe": detalhe}
    if citados:
        b = citados[0]
        resultado["detalhe"] += (
            f" A decisão aparece citada em enunciado do Boletim de "
            f"Jurisprudência {b['boletim']}/{b['ano_boletim']} desta base.")
        resultado["fonte"] = "boletins-jurisprudencia/boletim-jurisprudencia.jsonl"
    return resultado


def conferir_boletim(base, cit, sem_tema):
    achados = [b for b in base.boletins()
               if b.get("boletim") == cit["numero"]
               and b.get("ano_boletim") == cit["ano"]]
    if not achados:
        return {"status": NAO_ENCONTRADO,
                "detalhe": f"Boletim de Jurisprudência {cit['numero']}/{cit['ano']} "
                           f"não consta na base de enunciados."}
    return {"status": CONFERE,
            "detalhe": f"Boletim {cit['numero']}/{cit['ano']} localizado "
                       f"({len(achados)} enunciado(s) na base).",
            "fonte": "boletins-jurisprudencia/boletim-jurisprudencia.jsonl"}


def verificar(texto, base, sem_tema=False):
    resultados = []
    vistos = {}
    for cit in extrair_citacoes(texto):
        chave = (cit["tipo"], cit["citacao"].lower())
        if chave in vistos:
            vistos[chave]["ocorrencias"] += 1
            continue
        if cit["tipo"] == "outro_tribunal":
            resultado = {
                "status": FORA_ESCOPO,
                "detalhe": "Fonte de outro tribunal/órgão, fora do escopo "
                           "desta base (acórdãos só do TCU). Sinalizado; "
                           "não é acusação de invenção.",
            }
        elif cit["tipo"] == "acordao_tcu":
            resultado = conferir_acordao(base, cit, sem_tema)
        elif cit["tipo"] == "decisao_tcu":
            resultado = conferir_decisao(base, cit, sem_tema)
        elif cit["tipo"] == "boletim":
            resultado = conferir_boletim(base, cit, sem_tema)
        else:
            resultado = conferir_norma(base, cit, sem_tema)
        item = {**cit, **resultado, "ocorrencias": 1,
                "bloqueia": resultado["status"] in BLOQUEANTES}
        vistos[chave] = item
        resultados.append(item)
    return resultados


# -------------------------------------------------------------------- CLI

def relatorio_texto(resultados):
    linhas = []
    for r in resultados:
        marca = "BLOQUEIA" if r["bloqueia"] else "ok"
        linhas.append(f"[linha {r['linha']}] {r['citacao']}")
        linhas.append(f"  status: {r['status']} ({marca})")
        linhas.append(f"  {r['detalhe']}")
        if r.get("fonte"):
            linhas.append(f"  fonte na base: {r['fonte']}")
        if r.get("revisar_tema"):
            linhas.append("  revisar tema: poucas palavras em comum com a fonte.")
        if r["ocorrencias"] > 1:
            linhas.append(f"  ocorrências no texto: {r['ocorrencias']}")
    bloqueantes = sum(1 for r in resultados if r["bloqueia"])
    linhas.append("")
    linhas.append(f"Total: {len(resultados)} citação(ões) distinta(s), "
                  f"{bloqueantes} bloqueante(s).")
    return "\n".join(linhas)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Confere citações de um texto contra a base licitacoes-leis.")
    parser.add_argument("arquivo", help="arquivo .md/.txt a verificar, ou - para stdin")
    parser.add_argument("--base", default=str(Path(__file__).resolve().parent.parent),
                        help="raiz do repositório (padrão: pasta acima de programas/)")
    parser.add_argument("--json", action="store_true", help="relatório em JSON")
    parser.add_argument("--sem-tema", action="store_true",
                        help="desliga a checagem temática conservadora")
    args = parser.parse_args(argv)

    try:
        texto = sys.stdin.read() if args.arquivo == "-" else \
            Path(args.arquivo).read_text(encoding="utf-8")
        resultados = verificar(texto, Base(args.base), sem_tema=args.sem_tema)
    except (OSError, json.JSONDecodeError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
    else:
        print(relatorio_texto(resultados))
    return 1 if any(r["bloqueia"] for r in resultados) else 0


if __name__ == "__main__":
    sys.exit(main())
