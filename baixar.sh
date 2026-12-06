#!/bin/bash
# Baixa novamente leis, LC e decretos do recorte, da fonte ctresb/leis (main).
# Uso: ./baixar.sh
# NÃO inclui: Lei 14.133/2021 (integral, fonte Planalto — ver README.md)
# nem as Instruções Normativas (fonte: Portal de Compras do Governo Federal).
# Verificado em 06/12/2026.
set -e
BASE="https://raw.githubusercontent.com/ctresb/leis/main"
dl() { mkdir -p "$(dirname "$2")"; curl -fsSL "$BASE/$1" -o "$2"; echo "$(wc -c < "$2")  $2"; }
dl federal/leis-ordinarias/2011/lei-12462-2011-08-04.md leis/lei-12462-2011-rdc.md
dl federal/leis-ordinarias/2016/lei-13303-2016-06-30.md leis/lei-13303-2016-estatais.md
dl federal/leis-ordinarias/1995/lei-8987-1995-02-13.md leis/lei-8987-1995-concessoes.md
dl federal/leis-ordinarias/2004/lei-11079-2004-12-30.md leis/lei-11079-2004-ppp.md
dl federal/leis-ordinarias/2023/lei-14770-2023-12-22.md leis/lei-14770-2023-altera-14133.md
dl federal/leis-complementares/2006/lcp-123-2006-12-14.md leis-complementares/lc-123-2006.md
dl federal/decretos/2021/dec-10818-2021-09-27.md decretos/dec-10818-2021-bens-consumo.md
dl federal/decretos/2022/dec-10947-2022-01-25.md decretos/dec-10947-2022-pca.md
dl federal/decretos/2022/dec-11246-2022-10-27.md decretos/dec-11246-2022-agente-contratacao.md
dl federal/decretos/2023/dec-11430-2023-03-08.md decretos/dec-11430-2023.md
dl federal/decretos/2023/dec-11461-2023-03-31.md decretos/dec-11461-2023-leilao.md
dl federal/decretos/2023/dec-11462-2023-03-31.md decretos/dec-11462-2023-srp.md
dl federal/decretos/2024/dec-11878-2024-01-09.md decretos/dec-11878-2024-credenciamento.md
dl federal/decretos/2024/dec-11890-2024-01-22.md decretos/dec-11890-2024-margem-preferencia.md
dl federal/decretos/2015/dec-8538-2015-10-06.md decretos/dec-8538-2015-me-epp.md
