# Acórdãos do TCU — base limpa 2021–2026

Acórdãos do Tribunal de Contas da União convertidos dos CSVs oficiais de
dados abertos (`acordao-completo-AAAA.csv`, em
https://sites.tcu.gov.br/dados-abertos/jurisprudencia/) para Markdown enxuto
(metadados + sumário + decisão), com índice completo pesquisável por ano.
Gerado em 16/12/2026.

## Critério de limpeza

- Fora acórdãos **sigilosos e invalidados**;
- Só **tipos de controle**: representação, denúncia, auditoria, monitoramento,
  consulta, levantamento e recurso. **Tomada de contas especial fica fora**
  (é débito/ressarcimento, não tese sobre cláusula);
- **Plenário e Câmaras em pastas separadas** — colegiado é prioridade de
  busca, não corte: acórdão de Câmara também decide licitação;
- Palavra-chave de licitação/contrato **não corta**: vira a marca
  `Tema licitação/contrato: sim/não` em cada acórdão. Atenção: em anos mais
  antigos muitos acórdãos não têm sumário no CSV, então "não" pode significar
  apenas "não deu para saber pelo sumário".

## Estrutura

```
acordaos-tcu/
  AAAA/
    relatorio-etapas.md          contagem de cada corte do ano
    indice-AAAA-parteN.jsonl     TODOS os oficializados do ano (metadados +
                                 sumário + marca de tema) — é a ponte da busca
    plenario/
      acordaos-AAAA-plenario-enxuto-parteN.md
    camaras/
      acordaos-AAAA-camaras-enxuto(-parteN).md
```

Arquivos grandes são partidos em partes de até ~3,5 MB, cortadas entre
acórdãos (nunca no meio de um).

## Números

| Ano | Oficializados (índice) | Plenário | com tema | Câmaras | com tema |
|---|---:|---:|---:|---:|---:|
| 2021 | 41.371 | 2.191 | 516 | 965 | 75 |
| 2022 | 22.443 | 1.856 | 379 | 817 | 79 |
| 2023 | 28.485 | 1.648 | 429 | 645 | 126 |
| 2024 | 21.632 | 1.606 | 776 | 751 | 417 |
| 2025 | 18.478 | 1.840 | 916 | 752 | 434 |
| 2026 | 15.525 | 2.083 | 1.051 | 834 | 510 |
| **Total** | **147.934** | **11.224** | **4.067** | **4.764** | **1.641** |

Enxuto total: **15.988 acórdãos** de controle (2021–2026).

## Como consultar (verificação de edital em etapas)

1. **Enunciados primeiro**: procure a tese nos Boletins de Jurisprudência
   (`../boletins-jurisprudencia/temas/licitacoes.md` e `contratos.md`).
   Enunciado não é resumo oficial da deliberação — ele encontra, não confirma.
2. **Índice como ponte**: ligue o enunciado ao acórdão pelo
   `indice-AAAA-parteN.jsonl` do ano (número/ano/colegiado). Nem todo
   enunciado nasce em tipo de controle: em 2026, 25 de 117 enunciados de
   Licitações/Contratos apontavam para acórdãos fora do enxuto (19 de tomada
   de contas especial). Pelo índice, nenhum fica órfão.
3. **Confirmação no enxuto**: `plenario/` antes de `camaras/` (peso de
   precedente maior). Se o acórdão estiver fora do corte, confirme pelo
   índice e busque relatório/voto no CSV original do TCU só se precisar
   fundamentar — relatório e voto não estão nesta base, de propósito
   (volume de tokens).

## Base antiga nesta pasta

Os arquivos `acordao-completo-AAAA_partN.md` na raiz desta pasta são a
conversão anterior (2020–jun/2026, só Plenário, 13 campos, sem Câmaras e sem
índice). Para 2021–2026, use as pastas por ano acima; a conversão antiga só
continua sendo a única fonte aqui para **2020**.
