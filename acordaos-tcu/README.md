# Acórdãos do TCU — base limpa 2021–2026

Acórdãos do Tribunal de Contas da União convertidos dos CSVs oficiais de
dados abertos (`acordao-completo-AAAA.csv`, em
https://sites.tcu.gov.br/dados-abertos/jurisprudencia/) para Markdown enxuto
(metadados + sumário + decisão), com índice completo pesquisável por ano.
Gerado em 16/12/2026; regenerado em 18/12/2026 (itens A1/A2/A4).

## Critério de limpeza

- Fora acórdãos **sigilosos e invalidados**;
- **Tipos de controle**: representação, denúncia, auditoria, monitoramento,
  consulta, levantamento, recurso, acompanhamento e desestatização;
- Acórdãos **citados em Boletins de Jurisprudência** entram mesmo fora dos
  tipos acima, marcados com `Incluído por: Boletim NNN/AAAA` — **exceto
  tomada de contas especial, que não entra em hipótese alguma** (decisão
  do mantenedor em 18/12/2026; é débito/ressarcimento, não tese sobre
  cláusula). Foram 468 incluídos por citação em boletim;
- **Plenário e Câmaras em pastas separadas** — colegiado é prioridade de
  busca, não corte: acórdão de Câmara também decide licitação;
- Palavra-chave de licitação/contrato **não corta**: vira a marca
  `Tema licitação/contrato` em cada acórdão — `sim` quando aparece no
  sumário/assunto, `sim (pela decisão)` quando só aparece no texto da
  decisão, `não` nos demais casos.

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

Arquivos grandes são partidos em partes de até ~2,7 MB, cortadas entre
acórdãos (nunca no meio de um).

## Números

| Ano | Oficializados (índice) | Plenário | com tema | Câmaras | com tema |
|---|---:|---:|---:|---:|---:|
| 2021 | 41.371 | 2.401 | 1.297 | 1.032 | 473 |
| 2022 | 22.443 | 2.043 | 1.106 | 889 | 466 |
| 2023 | 28.485 | 1.844 | 1.137 | 712 | 463 |
| 2024 | 21.632 | 1.789 | 1.144 | 826 | 564 |
| 2025 | 18.478 | 2.070 | 1.398 | 799 | 580 |
| 2026 | 15.525 | 2.316 | 1.623 | 866 | 670 |
| **Total** | **147.934** | **12.463** | **7.705** | **5.124** | **3.216** |

Enxuto total: **17.587 acórdãos** (2021–2026), dos quais 10.921 com a
marca de tema (`sim` ou `sim (pela decisão)`).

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

O recorte desta base é 2021–2026.
