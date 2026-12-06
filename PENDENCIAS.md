# Pendências — antes de publicar

## 1. Nome e conta do repositório

Confirmar antes de criar no GitHub (repositório novo, não é fork):

- Conta: `licitacoesifma`? (é a conta do programa acordaos-clean-tcu)
- Nome sugerido: `licitacoes-leis`
- Público ou privado?

## 2. Normas que ficaram de fora — incluir?

- **Decreto 11.531/2023** (convênios e contratos de repasse) — no
  `ctresb/leis` só veio a retificação (881 bytes); o integral precisa
  ser buscado no Planalto, como foi feito com a 14.133.
- **Decreto 12.174/2024** (jornada 44h → 40h em serviços com dedicação
  exclusiva de mão de obra) e as INs ligadas a ele (190/2024, 176/2024,
  81/2024, 382/2025, 213/2025, 148/2026, 147/2026).
- **Decreto 7.983/2013** (orçamento de referência de obras) — remetido
  pela IN 91/2022.
- **Decreto 5.355/2005** (Cartão de Pagamento do Governo Federal, CPGF)
  — remetido pela IN 11/2023.
- **INs SEGES/ME 5/2022, 19/2022, 20/2022, 42/2021, 51/2021, 62/2021**
  — estão na lista do Portal de Compras, mas o objeto não foi conferido;
  verificar se entram no recorte.
- **Lei 12.232/2010** — licitações de publicidade.

## 3. Atualização

Os textos são compilados e podem mudar com alterações legislativas.
Para atualizar as leis/decretos, rodar `baixar.sh` e conferir o `diff`.
As INs e a 14.133 precisam ser baixadas novamente das fontes próprias
(ver cabeçalho de cada arquivo).
