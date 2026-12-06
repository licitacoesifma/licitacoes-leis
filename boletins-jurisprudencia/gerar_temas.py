#!/usr/bin/env python3
"""
Gera Markdown por tema a partir do JSONL 2019-2026.

Como funciona, e como personalizar:
  - TEMAS, abaixo, é um dicionário tema -> palavras-chave.
    Para criar um tema novo, adicione uma linha, ex:
        'Pregão': ['pregao', 'lance', 'ata de registro'],
    Para tirar um tema, apague a linha. Para ajustar, edite as palavras.
  - A classificação é por palavra-chave no ENUNCIADO, sem acento e
    sem maiúscula. Não é IA, não inventa tema: se a palavra está no
    texto, entra no tema; se não está, não entra.
  - Um enunciado pode estar em mais de um tema (ex: licitação + contrato).
    Por isso a soma dos arquivos é maior que 3.480. Cada arquivo de tema
    é completo para aquele tema, e cada entrada lista os outros temas
    dela em "Temas:".
  - "Outros" é o que não bateu em nenhum tema — 463 de 3.480 (13%).

Uso:
  python3 gerar_temas.py
  python3 gerar_temas.py --entrada workspace/tcu-boletins/data/boletim-2019-2026/boletim-jurisprudencia-2019-2026.jsonl --saida workspace/tcu-boletins/data/boletim-2019-2026/temas
"""
import argparse, json, os, re, unicodedata, collections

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
    # Palavra inteira, com plural opcional (s/es): "dispensa" casa com
    # "dispensa"/"dispensas", mas NÃO com "dispensável" — que era um
    # falso positivo na primeira versão, que usava substring.
    return re.compile(r'\b' + re.escape(kw) + r'(?:s|es)?\b')

_TEMAS_RE = None
def temas_de(texto):
    global _TEMAS_RE
    if _TEMAS_RE is None:
        _TEMAS_RE = {t: [_palavra_regex(k) for k in ks] for t, ks in TEMAS.items()}
    n = norm(texto)
    return [t for t, res in _TEMAS_RE.items() if any(r.search(n) for r in res)]

def slug(t):
    s = norm(t).replace(',', '').replace(' ', '-')
    return re.sub(r'-+', '-', s).strip('-')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--entrada', default='workspace/tcu-boletins/data/boletim-2019-2026/boletim-jurisprudencia-2019-2026.jsonl')
    ap.add_argument('--saida', default='workspace/tcu-boletins/data/boletim-2019-2026/temas')
    args = ap.parse_args()
    os.makedirs(args.saida, exist_ok=True)

    rows = [json.loads(l) for l in open(args.entrada, encoding='utf-8')]
    for r in rows:
        r['_temas'] = temas_de(r['enunciado'])

    por_tema = collections.defaultdict(list)
    for r in rows:
        if r['_temas']:
            for t in r['_temas']:
                por_tema[t].append(r)
        else:
            por_tema['Outros'].append(r)

    total_atribuicoes = sum(len(v) for v in por_tema.values())
    # Índice
    with open(os.path.join(args.saida, 'indice-temas.md'), 'w', encoding='utf-8') as f:
        f.write('# Boletins de Jurisprudência do TCU — por tema (2019–2026)\n\n')
        f.write(f'Total: **{len(rows)} enunciados**, 365 boletins (247/2019 a 611/2026).\n\n')
        f.write('Classificação por palavra-chave no enunciado — ver `gerar_temas.py`, dicionário `TEMAS`, para editar os temas e as palavras. ')
        f.write('Um enunciado pode estar em mais de um tema, por isso a soma abaixo ')
        f.write(f'({total_atribuicoes}) é maior que {len(rows)}.\n\n')
        f.write('| Tema | Enunciados | Arquivo |\n|---|---:|---|\n')
        ordem = sorted(por_tema.items(), key=lambda x: -len(x[1]))
        for tema, lst in ordem:
            f.write(f'| {tema} | {len(lst)} | [{slug(tema)}.md]({slug(tema)}.md) |\n')
        f.write('\n## Como usar\n\n')
        f.write('- Para pesquisar só um tema, abra só o arquivo daquele tema — a IA não precisa ler os outros.\n')
        f.write('- Cada entrada traz o boletim, o acórdão, o colegiado, o tipo, o relator e os outros temas dela.\n')
        f.write('- Para mudar os temas, edite `TEMAS` em `workspace/tcu-boletins/scripts/gerar_temas.py` e rode o script de novo.\n')

    for tema, lst in sorted(por_tema.items()):
        # Mais recentes primeiro: ano do boletim desc, nº do boletim desc
        lst_sorted = sorted(lst, key=lambda r: (r['ano_boletim'], int(r['boletim'])), reverse=True)
        with open(os.path.join(args.saida, slug(tema) + '.md'), 'w', encoding='utf-8') as f:
            f.write(f'# {tema} — Boletins de Jurisprudência do TCU (2019–2026)\n\n')
            f.write(f'{len(lst_sorted)} enunciados.\n\n')
            boletim_atual = None
            for r in lst_sorted:
                chave = f"{r['boletim']}/{r['ano_boletim']}"
                if chave != boletim_atual:
                    boletim_atual = chave
                    f.write(f'## Boletim {chave}\n\n')
                outros = ', '.join(t for t in r['_temas'] if t != tema) if r['_temas'] else ''
                f.write(f"### Acórdão {r['acordao']} — {r['colegiado']}\n\n")
                f.write(f"({r['tipo']}, Relator {r['relator']})\n\n")
                f.write(f"{r['enunciado']}\n\n")
                if outros:
                    f.write(f'Temas: {outros}.\n\n')
    print(f"{len(rows)} enunciados -> {len(por_tema)} arquivos em {args.saida}/")
    for tema, lst in sorted(por_tema.items(), key=lambda x: -len(x[1])):
        print(f"  {len(lst):4d}  {tema}")

if __name__ == '__main__':
    main()
