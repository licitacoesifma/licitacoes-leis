# Changelog

## 19/12/2026 — M6: índice por assunto dos manuais

- `manuais/<manual>-indice.json` para os 4 manuais (TCU 206 seções;
  AGU/MGI comuns 72; TIC 78; obras/engenharia 80), gerados por
  `programas/gerar_indice_manuais.py`: a IA pesquisa primeiro no
  índice e depois lê só o trecho entre `linha_inicio` e `linha_fim`.
  Resumos/palavras-chave são síntese automática, não texto oficial.

## 19/12/2026 — Verificador sinaliza Decisão do TCU

- `programas/verificador_citacoes.py`: "Decisão N/AAAA-Colegiado" do
  TCU (ex.: Decisão 215/1999-Plenário) agora é reconhecida e recebe o
  status `decisão do TCU, fora da base de acórdãos — conferir na fonte
  oficial` — sinaliza, não acusa invenção e não bloqueia, porque a
  base é de acórdãos 2021-2026, não de decisões. A extração exige
  número/ano com colegiado ou "TCU", para a palavra comum "decisão"
  não virar citação. Quando a decisão aparece citada num enunciado de
  boletim, o detalhe aponta o boletim (215/1999: Boletim 351/2021).
  São sete status. Testes: 25/25 passando.

## 19/12/2026 — Correção: IN 94/2022 e IN 11/2023 vigentes

- `programas/gerar_catalogo.py`: `revogada: null` no cabeçalho virava
  `bool("null") == True` e gravava a norma como revogada no catálogo.
  Agora só valor afirmativo explícito marca revogada; `null`, vazio e
  `false` são não revogada. Eram 2 arquivos com `null`
  (`in-94-2022-tic.md`, `in-11-2023-pagamento.md`) e 48 com `false`.
- `catalogo.json` e bloco "Estado atual" do README regenerados: 77
  normas, 0 revogadas, 182 arquivos.
- Testes do verificador: o caso "IN 94/2022 revogada" (errado) virou
  IN 94/2022 e IN 11/2023 `vigente`, sem bloquear; 20/20 passando.
- Limitação registrada: "Decisão N/AAAA-Colegiado" do TCU não é
  reconhecida como citação pelo verificador e passa sem aviso.

## 19/12/2026 — Verificador de citações

- `programas/verificador_citacoes.py`: confere citações de um texto
  (lei/artigo, decreto, IN, acórdão do TCU, boletim, outro tribunal)
  contra a base, somente leitura, com seis status — confere; vigente;
  existe, mas não trata disso; não encontrado; existe no índice, fora
  da base enxuta (tomada de contas especial nunca é "não encontrado");
  outro tribunal, fora do escopo (TCEstadual/STF/STJ/AGU, sem acusar
  invenção). Bloqueiam só "não encontrado" e "existe, mas não trata
  disso" (código de saída 1). Testes em
  `programas/teste_verificador_citacoes.py` (19 casos, incluindo a
  contagem 117 enunciados/19 TCE de 2026).

## 18/12/2026 — Melhorias para busca por IA (relatório de 18/12/2026)

- M1: `catalogo.json` na raiz, gerado por `programas/gerar_catalogo.py`
  (77 normas, arquivos de acórdãos com faixa de números/datas, boletins, manuais).
- M5: bloco "Estado atual" do README gerado por programa, entre
  marcadores `estado:inicio`/`estado:fim`, contando todos os arquivos.
- A3: decisão limpa dos restos da conversão HTML (título repetido,
  asteriscos soltos, linhas de metadados 1.1–1.7 da relação; orientações
  decisórias em 1.6/1.7 preservadas) e enxuto re-fatiado em partes de
  até ~2,7 MB.
- M3: enunciados dos boletins com `key_acordao` e `na_base_enxuta`;
  4 enunciados de 2021+ sem correspondência no índice, listados em
  `boletins-jurisprudencia/relatorio-limpeza.md`.
- A5: `decretos/valores-vigentes.md` com os valores de 2026 conferidos
  no Decreto nº 12.807/2025; valores de 2027 pendentes em `PENDENCIAS.md`.
- M4: `manuais/erratas.md` com o caso do Acórdão 3266/2022.
- A1: acórdãos citados em boletins incluídos na base enxuta (468),
  **exceto tomada de contas especial — TCE não entra** (decisão do
  mantenedor em 18/12/2026). Nos temas Licitações/Contratos/Obras
  2021+, 588 de 754 enunciados têm o acórdão na base; os 166 restantes
  são 165 TCE e 1 sem correspondência no índice.
- A2: acompanhamento e desestatização incluídos nos tipos de controle.
- A4: marca de tema também pela decisão (`sim (pela decisão)` em
  4.901 acórdãos; 10.921 com tema no total).
- Base regenerada dos CSVs oficiais do TCU 2021–2026: 15.988 →
  17.587 acórdãos na base enxuta; índice segue com 147.934.
- M2: schedule mensal do workflow de acórdãos **não publicado** — o
  app do GitHub não edita workflows (403); arquivo pronto para o
  mantenedor subir manualmente.
- Verificação: a skill `consulta.py` não está neste repositório; as
  verificações equivalentes foram feitas com grep/python sobre os
  arquivos (itens 9.2.2 do 1753/2026-Plenário e 9.7.1 do
  2527/2021-Plenário sem asterisco; 3266/2022 na Primeira Câmara;
  enunciado de visita técnica do 138/2024-Plenário presente).
