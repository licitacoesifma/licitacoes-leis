# Programas limpadores — TCU

Programas em Python (arquivo único, só biblioteca padrão) que geram as
bases de jurisprudência deste repositório. Rodam de dois jeitos:

## Online, no GitHub Actions (rotina)

- **Boletins** — workflow `boletins-semanal.yml`: toda sexta às 09:00
  (Fortaleza) baixa o CSV oficial dos Boletins de Jurisprudência, limpa
  e commita em `boletins-jurisprudencia/` se houver boletim novo.
  Também roda manualmente na aba **Actions**.
- **Acórdãos** — workflow `acordaos-manual.yml`: botão manual na aba
  **Actions**, informando o ano. Baixa o CSV do ano (~400 MB), limpa e
  commita em `acordaos-tcu/<ano>/`.

Se a validação de contagens falhar (base quebrada ou formato do TCU
mudou), o workflow para sem commitar nada.

## Local, no seu computador

```
python limpador_acordaos_tcu.py            # abre a janela
python limpador_acordaos_tcu.py --ano 2026 --saida pasta
python limpador_boletins_tcu.py            # abre a janela
python limpador_boletins_tcu.py --baixar --saida pasta
```

No Windows, instale o Python de python.org marcando
"Add python.exe to PATH" e dê dois cliques no arquivo `.py`.

## Critério de limpeza

- **Acórdãos**: fora sigilosos/invalidados; só tipos de controle
  (representação, denúncia, auditoria, monitoramento, consulta,
  levantamento, recurso — tomada de contas especial fora); Plenário e
  Câmaras em pastas separadas; palavra-chave de licitação/contrato vira
  a marca `Tema licitação/contrato: sim/não`, não corta.
- **Boletins**: período 2019 em diante; tag XML do acórdão estruturada
  em campos; HTML removido; duplicados entre boletins removidos
  mantendo o mais recente; classificação por tema por palavra-chave.

`montar_pacote.py` adapta a saída dos limpadores à estrutura do
repositório (fatia arquivos grandes em partes de até ~3,5 MB e valida
as contagens antes de montar qualquer coisa).
