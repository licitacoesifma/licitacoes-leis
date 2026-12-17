# Leis de Licitações e Contratos — recorte para consulta

Repositório enxuto com as normas federais de licitações e contratos
em vigor, em Markdown, para que o Claude (ou outro LLM) consulte o
texto direto, sem carregar um acervo inteiro.

**Estado atual: 77 normas, acórdãos do TCU 2021-2026 limpos (15.988 de controle: 11.224 do Plenário e 4.764 das Câmaras, + índice completo de 147.934 oficializados; conversão antiga 2020-jun/2026 mantida na raiz de `acordaos-tcu/`), Boletins de Jurisprudência do TCU até o 613/2026 (3.490 enunciados limpos, 2019-2026) e 4 manuais oficiais, ~198 MB, 172 arquivos** (verificado em 16/12/2026).
Repositório público:
https://github.com/licitacoesifma/licitacoes-leis

## Por que este repositório existe

Para auxiliar agentes de contratação e pregoeiros a fazer os artefatos
de licitação.

Este projeto reúne só as normas de licitações e contratos do regime
da Lei 14.133/2021 e correlatas, vigentes, em texto integral, para que
o Claude (ou outro LLM) consulte o texto direto. Parte das normas veio
do repositório [ctresb/leis](https://github.com/ctresb/leis), parte do
Planalto, do Portal de Compras e do DOU (ver "Origem de cada arquivo").

## O que o repositório é — e o que não é

- **É:** leis, lei complementar, decretos e instruções normativas
  (INs) **vigentes** do regime da Lei 14.133/2021 e de normas
  correlatas ainda vigentes (estatais, concessões, PPP, ME/EPP,
  publicidade), mais manuais oficiais selecionados em `manuais/`.
- **Não é:** arquivo histórico. Norma revogada ou substituída **não
  entra** — a lista das excluídas está em "Excluídas" abaixo.
- **Não entra:** minutas, listas de verificação e modelos da AGU
  (decisão do mantenedor em 06/12/2026 — são documentos de trabalho,
  não normas, com ciclo próprio de revisão). Também não entram
  portarias e medidas provisórias: o foco são **decretos
  e INs da Lei 14.133/2021**, mais as leis correlatas e os manuais
  oficiais selecionados pelo mantenedor.

## Critério do recorte

1. **Vigência verificada na fonte oficial** — Planalto (leis e
   decretos), Portal de Compras do Governo Federal e DOU (INs).
   A lista de "INs vigentes" do Portal **não** é usada como única
   prova: ela já se mostrou desatualizada (listava INs 42/2021 e
   62/2021 como vigentes embora a norma-base tivesse sido revogada).
   Cada norma teve objeto e vigência conferidos.
2. **Texto integral compilado** — não entram stubs, retificações
   isoladas nem trechos. Quando a fonte só tinha parte do texto
   (ex.: a 14.133 no `ctresb/leis` tinha só 3,3 KB, com apenas as
   partes vetadas republicadas), o integral foi buscado no Planalto.
3. **Só o regime vigente** — a Lei 8.666/1993 e a Lei 10.520/2002
   foram revogadas em 30/12/2023 e estão fora, assim como os
   decretos e INs fundados nelas.

Os textos têm caráter informativo e **não substituem a publicação no
Diário Oficial**. Confira sempre a fonte indicada no cabeçalho YAML
de cada arquivo antes de citar. Trechos com redação superada no
texto compilado estão marcados com `~~tachado~~`.

## Estrutura

| Pasta | O que tem |
|---|---|
| `leis/` | Lei 14.133/2021 (integral) e outras leis correlatas |
| `leis-complementares/` | LC 123/2006 (ME/EPP) |
| `decretos/` | Decretos que regulamentam a 14.133 e correlatos |
| `instrucoes-normativas/` | INs SEGES/MGI (e SGD, SLTI/MP) vigentes |
| `acordaos-tcu/` | Acórdãos do TCU 2021-2026 limpos, Plenário e Câmaras em pastas separadas + índice completo por ano; conversão antiga 2020-jun/2026 na raiz (ver `acordaos-tcu/README.md`) |
| `boletins-jurisprudencia/` | Boletins de Jurisprudência do TCU 2019-2026 por tema, em Markdown, + JSONL compacto (ver "Jurisprudência — Boletins de Jurisprudência do TCU") |
| `manuais/` | Manuais oficiais selecionados, em Markdown (ver "Manuais") |
| `baixar.sh` | Script para baixar novamente leis/decretos/LC da fonte `ctresb/leis` (não cobre INs, 14.133 nem normas buscadas no Planalto) |

Cada arquivo de norma tem um cabeçalho YAML com título, tipo,
número, data, ementa, situação (`revogada: false`), versão do texto,
URN quando houver, fonte exata e data do download.

## Conteúdo

### Lei principal

| Arquivo | Norma | Tamanho |
|---|---|---|
| `leis/lei-14133-2021.md` | **Lei 14.133/2021** — Lei de Licitações e Contratos Administrativos, texto integral compilado do Planalto, arts. 1º a 194 | 290 KB |

### Outras leis

| Arquivo | Norma | Tamanho |
|---|---|---|
| `leis/lei-12462-2011-rdc.md` | Lei 12.462/2011 — RDC (arts. 1º a 47-A revogados em 30/12/2023; arts. 48 a 70 vigentes) | 39 KB |
| `leis/lei-13303-2016-estatais.md` | Lei 13.303/2016 — Lei das Estatais | 122 KB |
| `leis/lei-8987-1995-concessoes.md` | Lei 8.987/1995 — Concessões | 43 KB |
| `leis/lei-11079-2004-ppp.md` | Lei 11.079/2004 — PPP | 45 KB |
| `leis/lei-14770-2023-altera-14133.md` | Lei 14.770/2023 — altera a 14.133 | 6,5 KB |
| `leis/lei-12232-2010-publicidade.md` | Lei 12.232/2010 — licitações de publicidade por agências de propaganda (arts. 1º a 22) | 30 KB |

### Lei complementar

| Arquivo | Norma | Tamanho |
|---|---|---|
| `leis-complementares/lc-123-2006.md` | LC 123/2006 — ME/EPP (arts. de licitações) | 256 KB |

### Decretos que regulamentam a 14.133

| Arquivo | Norma |
|---|---|
| `decretos/dec-10764-2021-comite-gestor.md` | Decreto 10.764/2021 — Comitê Gestor da Rede Nacional de Contratações Públicas (art. 174, § 1º) |
| `decretos/dec-10818-2021-bens-consumo.md` | Decreto 10.818/2021 — bens de consumo comum e de luxo (art. 20) |
| `decretos/dec-10929-2022-consultas-publicas.md` | Decreto 10.929/2022 — procedimento especial para consultas públicas de decretos da 14.133 |
| `decretos/dec-10947-2022-pca.md` | Decreto 10.947/2022 — Plano de Contratações Anual, PCA (art. 12, VII) |
| `decretos/dec-11246-2022-agente-contratacao.md` | Decreto 11.246/2022 — agente de contratação, equipe de apoio, comissão e fiscais/gestores (art. 8º, § 3º) |
| `decretos/dec-11430-2023.md` | Decreto 11.430/2023 — mão de obra de mulheres vítimas de violência doméstica e equidade como desempate |
| `decretos/dec-11461-2023-leilao.md` | Decreto 11.461/2023 — leilão eletrônico (art. 31) |
| `decretos/dec-11462-2023-srp.md` | Decreto 11.462/2023 — Sistema de Registro de Preços |
| `decretos/dec-11878-2024-credenciamento.md` | Decreto 11.878/2024 — credenciamento (art. 79) |
| `decretos/dec-11890-2024-margem-preferencia.md` | Decreto 11.890/2024 — margem de preferência (art. 26) |
| `decretos/dec-12174-2024.md` | Decreto 12.174/2024 — garantias trabalhistas na execução de contratos (jornada 44h → 40h) |
| `decretos/dec-12304-2024-programas-integridade.md` | Decreto 12.304/2024 — programas de integridade (art. 25, § 4º, art. 60, IV, art. 163) |
| `decretos/dec-12516-2025-altera-11430.md` | Decreto 12.516/2025 — altera o Decreto 11.430/2023 |
| `decretos/dec-12785-2025-bens-moveis-circularidade.md` | Decreto 12.785/2025 — circularidade de bens móveis inservíveis |
| `decretos/dec-12807-2025-atualizacao-valores.md` | Decreto 12.807/2025 — atualização dos valores da 14.133 (2025, vigente; os anteriores da série foram revogados em cadeia) |

### Outros decretos correlatos (texto integral compilado do Planalto)

| Arquivo | Norma |
|---|---|
| `decretos/dec-10899-2021-cipi.md` | Decreto 10.899/2021 — adequação do CIPI (Cadastro Integrado de Projetos de Investimento) |
| `decretos/dec-11531-2023.md` | Decreto 11.531/2023 — convênios e contratos de repasse (transferências da União) |
| `decretos/dec-7983-2013-orcamento-obras.md` | Decreto 7.983/2013 — orçamento de referência de obras e serviços de engenharia |
| `decretos/dec-5355-2005-cpgf.md` | Decreto 5.355/2005 — Cartão de Pagamento do Governo Federal, CPGF |
| `decretos/dec-8538-2015-me-epp.md` | Decreto 8.538/2015 — ME/EPP em licitações |

### Instruções Normativas — `instrucoes-normativas/`

Fonte principal: Portal de Compras do Governo Federal (gov.br/compras),
texto atualizado/consolidado. Exceções indicadas no cabeçalho de cada arquivo.

| Arquivo | Norma |
|---|---|
| `in-05-2017-execucao-indireta.md` | IN SEGES/MP 5/2017 — serviços sob execução indireta (aplicável à 14.133 por remissão da IN 98/2022) |
| `in-65-2021-pesquisa-precos.md` | IN SEGES/ME 65/2021 — pesquisa de preços |
| `in-67-2021-dispensa-eletronica.md` | IN SEGES/ME 67/2021 — dispensa eletrônica |
| `in-116-2021-pessoa-fisica.md` | IN SEGES/ME 116/2021 — participação de pessoa física |
| `in-26-2022-multa.md` | IN SEGES/ME 26/2022 — multa administrativa: dispensa, parcelamento, compensação e suspensão |
| `in-58-2022-etp.md` | IN SEGES 58/2022 — Estudos Técnicos Preliminares, ETP |
| `in-73-2022-menor-preco.md` | IN SEGES/ME 73/2022 — menor preço ou maior desconto (atualizada pela IN 79/2024) |
| `in-77-2022-ordem-cronologica.md` | IN SEGES/ME 77/2022 — ordem cronológica de pagamento |
| `in-81-2022-tr.md` | IN SEGES/ME 81/2022 — Termo de Referência, TR |
| `in-91-2022-valor-estimado-obras.md` | IN SEGES/ME 91/2022 — valor estimado de obras e engenharia (remete ao Decreto 7.983/2013; revoga a IN 72/2021) |
| `in-94-2022-tic.md` | IN SGD/ME 94/2022 — contratação de soluções de TIC (fonte: ctresb/leis, DOU) |
| `in-96-2022-maior-retorno.md` | IN SEGES/ME 96/2022 — maior retorno econômico |
| `in-98-2022-execucao-indireta.md` | IN SEGES/ME 98/2022 — execução indireta (remete à IN 5/2017) |
| `in-103-2022-locacao-imoveis.md` | IN SEGES/ME 103/2022 — seleção de imóveis para locação |
| `in-02-2023-tecnica-preco.md` | IN SEGES/MGI 2/2023 — técnica e preço |
| `in-04-2023-bens-consumo.md` | IN SEGES/MGI 4/2023 — regras complementares do Decreto 10.818/2021 |
| `in-08-2023-altera-67.md` | IN SEGES/MGI 8/2023 — altera a IN 67/2021 (dispensa eletrônica) |
| `in-11-2023-pagamento.md` | IN SEGES/MGI 11/2023 — pagamento e suprimento de fundos (remete ao Decreto 5.355/2005, CPGF; fonte: ctresb/leis, DOU) |
| `in-12-2023-melhor-tecnica.md` | IN SEGES/MGI 12/2023 — melhor técnica ou conteúdo artístico |
| `in-53-2023-sicaf-estrangeiras.md` | IN SEGES/MGI 53/2023 — Sicaf para empresas estrangeiras |
| `in-79-2024-altera-73.md` | IN SEGES/MGI 79/2024 — altera a IN 73/2022 (sorteio e margens de preferência) |
| `in-81-2024-compensacao-jornada.md` | IN SEGES/MGI 81/2024 — compensação de jornada em contratos com dedicação exclusiva (art. 3º, II, Decreto 12.174/2024). Não confundir com a IN 81/2022 (TR) |
| `in-176-2024-custos-minimos-remuneracao.md` | IN SEGES/MGI 176/2024 — custos mínimos de remuneração como garantia trabalhista em contratos com dedicação exclusiva (art. 5º, Decreto 12.174/2024) |
| `in-190-2024-reducao-jornada-40h.md` | IN SEGES/MGI 190/2024 — serviços com dedicação exclusiva aptos à redução de jornada 44h → 40h (art. 4º, parágrafo único, Decreto 12.174/2024) |
| `in-213-2025-ferias-terceirizados.md` | IN SEGES/MGI 213/2025 — organização e previsibilidade das férias dos terceirizados (art. 3º, I, Decreto 12.174/2024) |
| `in-382-2025-equidade-genero-desempate.md` | IN SEGES/MGI 382/2025 — ações de equidade entre mulheres e homens para fins de desempate em licitações (art. 5º do Decreto 11.430/2023; art. 60, III, Lei 14.133/2021) |
| `in-512-2025-dialogo-competitivo.md` | IN SEGES/MGI 512/2025 — diálogo competitivo (art. 32) |
| `in-147-2026-reembolso-creche.md` | IN SEGES/MGI 147/2026 — reembolso-creche em contratos com dedicação exclusiva (art. 3º, III, Decreto 12.174/2024; fonte: DOU) |
| `in-148-2026-altera-190-reducao-jornada.md` | IN SEGES/MGI 148/2026 — altera a IN 190/2024, inclui novos serviços aptos à redução de jornada (fonte: DOU) |

### INs incluídas na auditoria de 06/12/2026

Auditoria completa da página de INs vigentes do Portal de Compras
(~81 entradas). Entraram as vigentes dentro do recorte; as demais
ficaram em "Excluídas" ou "Fora do recorte" abaixo.

| Arquivo | Norma |
|---|---|
| `in-01-2010-sustentabilidade.md` | IN SLTI/MP 1/2010 — critérios de sustentabilidade ambiental nas contratações |
| `in-10-2012-pls.md` | IN SLTI/MP 10/2012 — Plano de Logística Sustentável, PLS (arts. 1º–15º + Anexos I–III) |
| `in-06-2014-remanejamento-arp.md` | IN SLTI/MP 6/2014 — remanejamento de quantitativos em ata de registro de preços |
| `in-02-2018-compra-institucional.md` | IN SEGES/MP 2/2018 — compras institucionais de órgãos e entidades (anexos revogados pela IN 3/2019) |
| `in-03-2018-sicaf.md` | IN SEGES/MP 3/2018 — Sicaf (texto atualizado; alterada pelas INs 10/2020 e 107/2020) |
| `in-06-2018-clausulas-trabalhistas-obras.md` | IN SEGES/MP 6/2018 — cláusulas trabalhistas em obras e serviços de engenharia |
| `in-07-2018-altera-05-2017.md` | IN SEGES/MP 7/2018 — altera a IN 5/2017 (execução indireta) |
| `in-11-2018-reuse-gov.md` | IN SEGES/MP 11/2018 — Reuse.Gov, reutilização e alienação de bens (⚠️ inclusão limítrofe) |
| `in-03-2019-altera-02-2018-compra-institucional.md` | IN SEGES/ME 3/2019 — altera a IN 2/2018 e revoga seus anexos |
| `in-10-2020-altera-03-2018-sicaf.md` | IN SEGES/ME 10/2020 — altera a IN 3/2018 (Sicaf; texto atualizado) |
| `in-49-2020-altera-05-2017.md` | IN SEGES/ME 49/2020 — altera a IN 5/2017 (execução indireta) |
| `in-64-2020-altera-10-2020-sicaf.md` | IN SEGES/ME 64/2020 — altera a IN 10/2020 (Sicaf) |
| `in-107-2020-altera-03-2018-sicaf.md` | IN SEGES/ME 107/2020 — altera a IN 3/2018 (Sicaf) |
| `in-51-2021-almoxarifado-virtual.md` | IN SEGES/ME 51/2021 — Almoxarifado Virtual Nacional (⚠️ inclusão limítrofe) |
| `in-52-2025-contrata-brasil.md` | IN SEGES/MGI 52/2025 — Contrata+Brasil, compras de ME/EPP (texto original; alterada pela IN 460/2025) |
| `in-82-2025-antecipagov.md` | IN SEGES/MGI 82/2025 — AntecipaGov, operações de crédito de fornecedores (vigência 02/06/2025; revoga a IN 53/2020) |
| `in-381-2025-anexo-in-190.md` | IN SEGES/MGI 381/2025 — altera o Anexo I da IN 190/2024 (novos serviços aptos à redução de jornada; fonte: DOU) |
| `in-460-2025-altera-52-contrata-brasil.md` | IN SEGES/MGI 460/2025 — altera a IN 52/2025 (texto da republicação do DOU) |
| `in-129-2026-altera-512-dialogo-competitivo.md` | IN SEGES/MGI 129/2026 — altera a IN 512/2025 (diálogo competitivo) |
| `in-494-2026-ciclos.md` | IN SEGES/MGI 494/2026 — CICLOS, sistema de gestão dos Planos de Logística Sustentável, PLS (arts. 1º–25º + Anexo I; duas linhas do Anexo I vieram vazias na leitura do Portal — ver nota no arquivo) |

## Jurisprudência — Acórdãos do TCU

**Base nova (16/12/2026) — use esta para 2021-2026:** acórdãos limpos
direto dos CSVs oficiais do TCU, só tipos de controle (representação,
denúncia, auditoria, monitoramento, consulta, levantamento, recurso;
tomada de contas especial fora), **Plenário e Câmaras em pastas
separadas** (`acordaos-tcu/AAAA/plenario/` e `acordaos-tcu/AAAA/camaras/`),
marca `Tema licitação/contrato: sim/não` em cada acórdão e **índice
completo do ano** (`acordaos-tcu/AAAA/indice-AAAA-parteN.jsonl`, todos os
oficializados) como ponte de busca. Total: **15.988 acórdãos de controle**
(11.224 Plenário + 4.764 Câmaras) e **147.934 oficializados no índice**.
Critério, números por ano e o método de consulta em etapas (enunciado
encontra → índice liga → enxuto confirma) estão em
[`acordaos-tcu/README.md`](acordaos-tcu/README.md).

**Base antiga (mantida):** os arquivos `acordao-completo-AAAA_partN.md`
na raiz de `acordaos-tcu/` são a conversão anterior, só Plenário e 13
campos. Para 2021-2026 ela está superada pela base nova; continua sendo
a única fonte aqui para **2020**. Descrição original dela:
em Markdown, divididos por ano e em partes (cada parte com cerca de
1.100 acórdãos), para consulta de jurisprudência sobre licitações e
contratos. Fonte: repositório
[licitacoesifma/acordaos-tcu](https://github.com/licitacoesifma/acordaos-tcu)
("Acórdãos do TCU para licitações e contratos - base de 2020 a junho
de 2026"), baixados em 06/12/2026 com o tamanho conferido arquivo a
arquivo.

Cada arquivo começa com o total de acórdãos do ano e traz um acórdão
por seção (`## ACÓRDÃO N/ANO ...`), com os campos: chave (KEY), tipo,
título, número do acórdão, ano, colegiado, relator, acórdãos
relacionados, tipo de processo, entidade, assunto, sumário e o texto
da decisão. Não trazem relatório nem voto — só o sumário e a decisão.

| Arquivo | Ano | Acórdãos | Tamanho |
|---|---|---|---|
| `acordaos-tcu/acordao-completo-2020_part1.md` | 2020 | 1.098 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2020_part2.md` | 2020 | 1.081 | 3,5 MB |
| `acordaos-tcu/acordao-completo-2020_part3.md` | 2020 | 679 | 2,3 MB |
| `acordaos-tcu/acordao-completo-2021_part1.md` | 2021 | 1.071 | 3,5 MB |
| `acordaos-tcu/acordao-completo-2021_part2.md` | 2021 | 1.115 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2021_part3.md` | 2021 | 479 | 1,5 MB |
| `acordaos-tcu/acordao-completo-2022_part1.md` | 2022 | 1.086 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2022_part2.md` | 2022 | 1.088 | 3,5 MB |
| `acordaos-tcu/acordao-completo-2022_part3.md` | 2022 | 145 | 537 KB |
| `acordaos-tcu/acordao-completo-2023_part1.md` | 2023 | 1.082 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2023_part2.md` | 2023 | 1.050 | 3,4 MB |
| `acordaos-tcu/acordao-completo-2024_part1.md` | 2024 | 1.033 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2024_part2.md` | 2024 | 1.023 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2024_part3.md` | 2024 | 148 | 479 KB |
| `acordaos-tcu/acordao-completo-2025_part1.md` | 2025 | 932 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2025_part2.md` | 2025 | 934 | 3,6 MB |
| `acordaos-tcu/acordao-completo-2025_part3.md` | 2025 | 638 | 2,3 MB |
| `acordaos-tcu/acordao-completo-2026.md` | 2026 (até junho) | 631 | 2,6 MB |

Total: **15.313 acórdãos** (2020: 2.858; 2021: 2.665; 2022: 2.319;
2023: 2.132; 2024: 2.204; 2025: 2.504; 2026: 631).

## Jurisprudência — Boletins de Jurisprudência do TCU

Boletins de Jurisprudência do TCU de 2019 a 2026 (247/2019 a 613/2026),
3.490 enunciados limpos em 366 boletins, em Markdown por tema, para
consulta rápida de teses. Fonte: arquivo boletim-jurisprudencia.csv dos
dados abertos do TCU (6.183 enunciados, 613 boletins, 2013-2026),
filtrado para 2019-2026, com duplicados removidos (10) e a tag XML do
acórdão estruturada em campos. Atualizado em 16/12/2026
(`boletins-jurisprudencia/relatorio-limpeza.md`). Enunciado não é resumo
oficial da deliberação: ele encontra a tese, a confirmação é no acórdão
(ver `acordaos-tcu/README.md`).

Cada entrada traz boletim, acórdão, colegiado, tipo, relator e o
enunciado completo. Um enunciado pode estar em mais de um tema, por
isso a soma dos temas é maior que 3.490.

Ponto de entrada: `boletins-jurisprudencia/temas/indice-temas.md`.
Para processar em lote, use
`boletins-jurisprudencia/boletim-jurisprudencia-2019-2026.jsonl` (um
enunciado por linha, campos boletim, ano_boletim, enunciado, acordao,
colegiado, tipo, relator). A classificação é por palavra-chave no
enunciado, definida no dicionário TEMAS em
`boletins-jurisprudencia/gerar_temas.py` — edite-o e rode o script
para regenerar os temas.

| Tema | Enunciados | Arquivo |
|---|---:|---|
| Processo, Recursos e Sanções | 1.062 | `temas/processo-recursos-e-sancoes.md` |
| Tomada de Contas e Responsabilidade | 663 | `temas/tomada-de-contas-e-responsabilidade.md` |
| Licitações | 657 | `temas/licitacoes.md` |
| Pessoal e Remuneração | 617 | `temas/pessoal-e-remuneracao.md` |
| Outros | 510 | `temas/outros.md` |
| Contratos | 435 | `temas/contratos.md` |
| Orçamento, Finanças e Repasses | 361 | `temas/orcamento-financas-e-repasses.md` |
| Controle, Auditoria e Fiscalização | 286 | `temas/controle-auditoria-e-fiscalizacao.md` |
| Prescrição e Prazos | 254 | `temas/prescricao-e-prazos.md` |
| Obras e Engenharia | 189 | `temas/obras-e-engenharia.md` |
| Saúde | 84 | `temas/saude.md` |

## Manuais

Manuais oficiais selecionados pelo mantenedor, em Markdown, para
consulta junto às normas e à jurisprudência. Manual é orientação,
não norma: em caso de divergência, prevalecem a lei, o decreto e a
IN vigentes.

| Arquivo | Manual | Tamanho |
|---|---|---|
| `manuais/manual-tcu-licitacoes-contratos-5ed-v4-2026.md` | **Manual do TCU - Licitações e Contratos - versão dez/2026** (título oficial: *Licitações e Contratos: Orientações e Jurisprudência do TCU*), 5ª edição, versão 4.0, Brasília: TCU, Secretaria-Geral da Presidência, 2026, 1.046 p. (Portal TCU e manual interativo exibem atualização em 14/12/2026; a capa do PDF traz "Atualizado em 7/10/2026"). Texto integral convertido para Markdown a partir do PDF oficial, com títulos de capítulo marcados e os quadros da Figura 11 e dos Quadros 253/254 em tabela Markdown; os demais quadros seguem como texto corrido. Substitui a versão de 2025 (1.017 p.), removida. Reprodução permitida pelo TCU, em parte ou no todo, sem alteração do conteúdo, desde que citada a fonte e sem fins comerciais | 3,4 MB |
| `manuais/instrumento-padronizacao-procedimentos-contratacao-agu-mgi-2024.md` | **AGU/MGI — Instrumento de Padronização dos Procedimentos de Contratação**, Brasília: AGU/MGI, 2023 (versão de fevereiro de 2024), 93 p. Referência técnico-jurídica para a instrução das contratações comuns: planejamento, DFD, equipe de planejamento, ETP, gerenciamento de riscos, pesquisa de preços, TR, minuta de edital e de contrato, autorização e lista de verificação. Não aborda as especificidades de obras e serviços de engenharia, TIC, publicidade nem diálogo competitivo | 183 KB |
| `manuais/instrumento-padronizacao-procedimentos-contratacao-tic-agu-mgi-2024.md` | **AGU/MGI — Instrumento de Padronização dos Procedimentos de Contratação de Soluções de Tecnologia da Informação e Comunicação (TIC)**, fase de planejamento da contratação, edição atualizada em setembro de 2024, 137 p. Complementa o Instrumento de contratações comuns no segmento de TIC: aspectos gerais, DFD, equipe de planejamento, ETP, gerenciamento de riscos, pesquisa de preços, TR, minuta de edital e de contrato, autorização e lista de verificação. Texto integral convertido para Markdown a partir do PDF oficial | 309 KB |
| `manuais/instrumento-padronizacao-procedimentos-contratacao-obras-servicos-engenharia-agu-mgi-2023.md` | **AGU/MGI — Instrumento de Padronização dos Procedimentos de Contratação de Obras e Serviços de Engenharia**, Brasília: AGU/MGI, 2023, 186 p. (apresentação de 22/11/2023). Referência técnico-jurídica para a instrução das contratações de obras e serviços de engenharia: planejamento, DFD, equipe de planejamento, ETP, gerenciamento de riscos, definições técnicas, anteprojeto, TR, projeto básico, projeto executivo, minuta de edital e de contrato, SRP/ata, autorização e lista de verificação. Complementa os Instrumentos de contratações comuns e de TIC no segmento de obras e engenharia. Texto integral em Markdown | 462 KB |

## Excluídas por revogação / substituição

Aplicando o mesmo critério da Lei 8.666/1993 (substituída pela 14.133):

- **Lei 8.666/1993** — revogada em 30/12/2023 (art. 193 da 14.133)
- **Lei 10.520/2002 (pregão)** — revogada em 30/12/2023
- **Decreto 7.892/2013 (SRP antigo)** — revogado pelo Decreto 11.462/2023, art. 40, I
- **Decreto 10.024/2019 (pregão eletrônico)** — base legal (Lei 10.520) revogada; pregão novo segue a 14.133 e a IN 73/2022
- **Decretos de atualização de valores 10.922/2021, 11.317/2022, 11.871/2023 e 12.343/2024** — revogados em cadeia (10.922 pelo 11.317; 11.317 pelo 11.871; 11.871 pelo 12.343; 12.343 pelo 12.807); o vigente é o Decreto 12.807/2025
- **IN SEGES/ME 40/2020 (ETP antiga)** — substituída pela IN 58/2022
- **IN SEGES/ME 72/2021 (valor estimado de obras)** — revogada pela IN 91/2022
- **IN SEGES/ME 75/2021 (fiscais e gestores)** — revogada pela IN 90/2022
- **IN SEGES/ME 42/2021 e IN SEGES/ME 62/2021** — sem objeto vigente: alteravam a IN 53/2020 (operação de crédito com cessão fiduciária), revogada pelo art. 19 da IN SEGES/MGI 82/2025 (vigência em 02/06/2025). A disciplina atual do tema é a IN 82/2025
- **IN SEGES/ME 76/2020** — sem objeto vigente: mesmo fundamento (alterava a IN 53/2020, revogada pela IN 82/2025)
- **IN SLTI/MP 5/2013** — RDC (Lei 12.462/2011, arts. 1º–47-A revogados pela 14.133)
- **IN SEGES/ME 206/2019** — base no Decreto 10.024/2019, fundado na Lei 10.520/2002, revogada em 30/12/2023
- **IN SEGES/ME 73/2020 (pesquisa de preços antiga)** — sucedida pela IN 65/2021
- **IN SLTI/MP 2/2016 (ordem cronológica antiga)** — sucedida pela IN 77/2022
- **INs meramente revogatórias** (sem regra própria): 90/2022, 20/2022, 102/2020, 16/2020, 12/2020 e 210/2019

Se fizer falta alguma delas para consulta histórica, é só pedir que eu
reponho numa pasta `historico/`.

## Fora do recorte (verificadas em 06/12/2026)

Normas vigentes, mas que não tratam de licitação/contrato no regime
da 14.133 — por isso não entraram:

- **IN SEGES/ME 5/2022** — aquisição de passagens aéreas (altera a IN 3/2015)
- **IN SEGES/ME 19/2022** — Modelo de Governança e Gestão (Gestão.gov.br) para parcerias via Plataforma +Brasil
- **IN SEGES/MGI 412/2025** — transporte terrestre administrativo
- **INs de passagens aéreas e bagagem:** 3/2015 e 5/2018 (passagens), 4/2017 (bagagens despachadas)
- **IN SEGES/ME 4/2018** — elaboração e redação de atos normativos
- **INs de doação de bens móveis e serviços:** 96/2020 e 6/2019
- **INs de unidades protocolizadoras:** 13/2020 e 50/2020
- **Outras:** 3/2008 (veículos oficiais), 12/1997 (telefonia), 06/1995 (reciclagem de papel), 205/1988 (uso de material no SISG), 183/1986 (acidentes com veículos oficiais), 2/2011 (SIASG), 9/2012 (contenção de despesas), 142/1983 (designação de material de consumo/permanente, Lei 4.320/1964)

> ⚠️ **Decisão pendente:** a IN 51/2021 (Almoxarifado Virtual Nacional)
> estava nesta lista de fora do recorte, mas foi **incluída** na
> auditoria de 06/12/2026 por ser da mesma família temática da IN 4/2023
> (já no repositório). Se o recorte dever ficar estrito, é só pedir para
> remover. O mesmo vale para a IN 11/2018 (Reuse.Gov — alienação é
> modalidade licitatória, art. 28 da 14.133).

## Origem de cada arquivo

- **Leis, LC, decretos (exceto 14.133):** `ctresb/leis`, commit
  `c9f21b4ab11aa0d7ca6fe861d75028e94219c2d6`, baixados em 06/12/2026.
  Cada arquivo mantém o cabeçalho YAML original, com `urn` e `fonte`.
- **Lei 14.133/2021:** texto integral compilado do Planalto,
  `planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm`,
  baixado em 06/12/2026. Trechos tachados no original estão marcados
  com `~~tachado~~`. Atenção: no `ctresb/leis` esse arquivo tinha só
  3,3 KB, com apenas as partes vetadas republicadas — por isso foi
  buscado direto no Planalto.
- **INs:** Portal de Compras do Governo Federal, baixadas em 06/12/2026,
  exceto IN 11/2023 e IN 94/2022, que vieram do `ctresb/leis` (DOU),
  e IN 147/2026, IN 148/2026 e IN 381/2025, que vieram do DOU (in.gov.br).
  Em 06/12/2026 foi feita auditoria completa da página de INs vigentes
  do Portal (~81 entradas): cada IN faltante teve objeto e vigência
  conferidos no DOU ou na norma que a altera/revoga, porque a lista do
  Portal já se mostrou desatualizada (listava INs 42/2021 e 62/2021 como
  vigentes embora a base tivesse sido revogada). Exceção de fonte: a IN
  52/2025 veio do PDF do DOU espelhado no site do Governo do ES (o link
  do Portal falhou e a URL direta do DOU retornou 404); a IN 494/2026
  veio da página do Portal (duas linhas do Anexo I vieram vazias na
  leitura — ver nota no arquivo).
- **Decretos 11.531/2023, 12.174/2024, 7.983/2013 e 5.355/2005 e Lei
  12.232/2010:** texto integral compilado do Planalto, baixados em
  06/12/2026 (mesmo método da 14.133). O acesso direto ao Planalto por
  `curl` estava bloqueado neste ambiente; os textos foram extraídos via
  fetch da página e conferidos artigo a artigo.
- **Cruzamento com o quadro oficial de regulamentação:** em 06/12/2026
  os decretos e INs da tabela "Lista de Atos Normativos e Estágios de
  Regulamentação da Lei nº 14.133/2021" (atualizada em 15/01/2026)
  foram conferidos um a um com o repositório; os publicados e vigentes
  que faltavam foram incluídos (ex.: Decretos 10.764/2021, 12.304/2024
  e 12.807/2025).

O script `baixar.sh` baixa novamente as leis/decretos/LC da fonte
`ctresb/leis`. As INs, a 14.133 e as normas buscadas no Planalto têm
fontes próprias (ver cabeçalho de cada arquivo) — o `baixar.sh` não
as cobre.

## Como o Claude consulta

- Clone o repositório e leia o arquivo da norma pelo caminho da tabela acima.
- Ou consulte direto pelo GitHub, pelas pastas `leis/`, `decretos/`,
  `leis-complementares/`, `instrucoes-normativas/`,
  `boletins-jurisprudencia/` e `manuais/`.


## Histórico resumido

- **06/12/2026** — criação do repositório com 38 normas (14.133
  integral do Planalto, decretos e INs centrais).
- **06/12/2026** — inclusão das pendências originais (+12 normas:
  Decretos 11.531/2023, 12.174/2024, 7.983/2013, 5.355/2005, Lei
  12.232/2010 e INs do Decreto 12.174).
- **06/12/2026** — auditoria completa das INs SEGES vigentes (+20
  normas, incluindo INs 381/2025 e 82/2025).
- **06/12/2026** — cruzamento com o quadro oficial de regulamentação
  da 14.133 (+7 decretos publicados e vigentes que faltavam).
- **06/12/2026** — inclusão dos Boletins de Jurisprudência do TCU
  2019-2026 por tema (3.480 enunciados, 365 boletins, 15 arquivos em
  boletins-jurisprudencia/).
- **13/12/2026** — inclusão do Manual de Licitações & Contratos do
  TCU, 5ª edição (2025), texto integral em
  `manuais/manual-tcu-licitacoes-contratos-5ed-2025.md`.
- **13/12/2026** — inclusão do Instrumento de Padronização dos
  Procedimentos de Contratação AGU/MGI (versão de fevereiro de
  2024), para contratações comuns, em
  `manuais/instrumento-padronizacao-procedimentos-contratacao-agu-mgi-2024.md`.
- **15/12/2026** — inclusão do Instrumento de Padronização dos
  Procedimentos de Contratação de Soluções de TIC AGU/MGI (edição
  atualizada em setembro de 2024), convertido de PDF para Markdown,
  em `manuais/instrumento-padronizacao-procedimentos-contratacao-tic-agu-mgi-2024.md`.
- **16/12/2026** — atualização do Manual de Licitações & Contratos do
  TCU para a 5ª edição, versão 4.0 (2026, 1.046 p.), em
  `manuais/manual-tcu-licitacoes-contratos-5ed-v4-2026.md`,
  substituindo e removendo a versão de 2025
  (`manuais/manual-tcu-licitacoes-contratos-5ed-2025.md`).
- **16/12/2026** — inclusão do Instrumento de Padronização dos
  Procedimentos de Contratação de Obras e Serviços de Engenharia
  AGU/MGI (2023, 186 p.), em
  `manuais/instrumento-padronizacao-procedimentos-contratacao-obras-servicos-engenharia-agu-mgi-2023.md`.
- **16/12/2026** — base nova de acórdãos do TCU 2021-2026 limpa dos
  CSVs oficiais (15.988 de controle: 11.224 Plenário + 4.764 Câmaras,
  pastas separadas por ano, índice completo de 147.934 oficializados) e
  Boletins de Jurisprudência atualizados até o 613/2026 (3.490
  enunciados limpos). Ver `acordaos-tcu/README.md`.
