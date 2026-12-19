#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Testes do verificador_citacoes.py contra a base real deste repositório.

Uso (na raiz do repositório):
    python programas/teste_verificador_citacoes.py
    python programas/teste_verificador_citacoes.py --base /caminho/do/repo

Cada caso usa uma citação real (ou inventada, quando é esse o teste) e
confere o status obtido. Sai com código 1 se algum caso falhar.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "verificador_citacoes", AQUI / "verificador_citacoes.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

CASOS = [
    # (descrição, texto, status esperado, bloqueia?)
    ("acórdão TCU na base enxuta confere",
     "É irregular o chamamento público presencial de entidade do Sistema S "
     "sem motivação para afastar a forma eletrônica, conforme o "
     "Acórdão 3138/2026 - Plenário do TCU.",
     vc.CONFERE, False),
    ("acórdão real de tomada de contas especial fora da enxuta",
     "Não se conhece de recurso interposto em nome de responsável falecido, "
     "nos termos do Acórdão 3156/2026 - Plenário.",
     vc.FORA_ENXUTA, False),
    ("acórdão inventado não é encontrado",
     "Conforme o Acórdão 9999/2026 - Plenário, a exigência é regular.",
     vc.NAO_ENCONTRADO, True),
    # 6267/2026 só existe na Primeira Câmara (números se repetem entre
    # colegiados, por isso o caso usa um número de câmara citado como Plenário).
    ("acórdão real com colegiado trocado",
     "Conforme o Acórdão 6267/2026 - Plenário, a exigência é regular.",
     vc.NAO_ENCONTRADO, True),
    ("acórdão real com ano trocado",
     "Conforme o Acórdão 3138/2024 - Plenário, a exigência é regular.",
     vc.NAO_ENCONTRADO, True),
    ("Tribunal de Contas do Estado fora do escopo",
     "O Acórdão 123/2024 do TCE/MA tratou de contratação municipal.",
     vc.FORA_ESCOPO, False),
    ("STF fora do escopo",
     "Segundo o STF, a norma é constitucional.",
     vc.FORA_ESCOPO, False),
    ("STJ fora do escopo",
     "O STJ firmou entendimento sobre o tema.",
     vc.FORA_ESCOPO, False),
    ("parecer da AGU fora do escopo",
     "Conforme parecer da AGU sobre o assunto, o procedimento é válido.",
     vc.FORA_ESCOPO, False),
    ("artigo da Lei 14.133 vigente",
     "A dispensa de licitação está prevista no art. 75, inciso XV, "
     "da Lei nº 14.133/2021.",
     vc.VIGENTE, False),
    ("IN vigente",
     "O estudo técnico preliminar segue a IN SEGES nº 58/2022.",
     vc.VIGENTE, False),
    ("decreto vigente",
     "O plano de contratações anual segue o Decreto nº 10.947/2022.",
     vc.VIGENTE, False),
    # IN 94/2022 e IN 11/2023 têm `revogada: null` no cabeçalho e são
    # vigentes; o gerador de catálogo já as gravou como revogadas por
    # bool("null") == True (corrigido em 19/12/2026). Estes casos travam
    # a regressão: citação a elas tem de sair `vigente`, sem bloquear.
    ("IN 94/2022 de TIC vigente (revogada: null no cabeçalho)",
     "A contratação de TIC segue a IN nº 94/2022.",
     vc.VIGENTE, False),
    ("IN 11/2023 de pagamento vigente (revogada: null no cabeçalho)",
     "O pagamento segue a IN nº 11/2023.",
     vc.VIGENTE, False),
    ("lei fora do acervo vigente",
     "Nos termos da Lei nº 8.666/1993, o procedimento é válido.",
     vc.NAO_ENCONTRADO, True),
    ("artigo inexistente da Lei 14.133",
     "Conforme o art. 999 da Lei nº 14.133/2021, o ato é válido.",
     vc.NAO_ENCONTRADO, True),
    ("boletim existente confere",
     "A tese consta do Boletim de Jurisprudência nº 613/2026 do TCU.",
     vc.CONFERE, False),
    ("boletim inexistente",
     "A tese consta do Boletim de Jurisprudência nº 999/2026 do TCU.",
     vc.NAO_ENCONTRADO, True),
    # Decisão do TCU: a base é de acórdãos 2021-2026, não de decisões.
    # Sinaliza para conferência na fonte oficial, sem bloquear e sem
    # acusar invenção (autorizado pelo mantenedor em 19/12/2026).
    ("decisão do TCU sinalizada sem bloquear",
     "As exigências são as da Decisão 215/1999-Plenário do TCU.",
     vc.DECISAO_FORA_BASE, False),
    ("decisão do TCU em variação de formato",
     "Conforme a Decisão nº 215/1999 – Plenário, a alteração é possível.",
     vc.DECISAO_FORA_BASE, False),
    ("decisão do TCU sem colegiado, com contexto TCU",
     "Nos termos da Decisão 215/1999 do TCU, a alteração é possível.",
     vc.DECISAO_FORA_BASE, False),
    ("acórdão real citado para assunto estranho",
     "A emergência decorrente de enchente, desabamento, soterramento e "
     "isolamento de comunidades ribeirinhas autoriza a medida, conforme o "
     "Acórdão 3138/2026 - Plenário.",
     vc.NAO_TRATA, True),
]


# Textos sem citação: a palavra comum "decisão", mesmo com número/ano,
# não pode virar citação do TCU sem colegiado ou contexto TCU.
CASOS_SEM_CITACAO = [
    ("decisão comum com número/ano não é citação",
     "A decisão 12/2026 da comissão de licitação foi publicada no mural."),
    ("decisão comum sem número não é citação",
     "A decisão sobre o recurso será tomada na próxima reunião."),
]


def testar_contagem_tce(base):
    """Trava os números conferidos em 19/12/2026: pelo ano do acórdão,
    117 enunciados de Licitações/Contratos com acórdão de 2026, 19 fora
    da base enxuta, todos de tomada de contas especial no índice."""
    enunciados = [
        b for b in base.boletins()
        if b.get("acordao", "").endswith("/2026")
        and set(b.get("temas", [])) & {"Licitações", "Contratos"}]
    fora = [b for b in enunciados if not b.get("na_base_enxuta")]
    indice = {r["KEY"]: r for r in base.indice_do_ano(2026)}
    tipos = {indice[b["key_acordao"]]["TIPOPROCESSO"] for b in fora}
    ok = (len(enunciados) == 117 and len(fora) == 19
          and tipos == {"TOMADA DE CONTAS ESPECIAL (TCE)"})
    return ok, (f"enunciados={len(enunciados)} fora={len(fora)} tipos={tipos}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=str(AQUI.parent))
    args = parser.parse_args()
    base = vc.Base(args.base)
    falhas = 0
    for descricao, texto, esperado, bloqueia in CASOS:
        resultados = vc.verificar(texto, base)
        if len(resultados) != 1:
            print(f"FALHA {descricao}: {len(resultados)} citações extraídas "
                  f"(esperado 1): {json.dumps(resultados, ensure_ascii=False)}")
            falhas += 1
            continue
        r = resultados[0]
        ok = r["status"] == esperado and r["bloqueia"] == bloqueia
        print(f"{'ok   ' if ok else 'FALHA'} {descricao}: "
              f"status={r['status']!r} bloqueia={r['bloqueia']}")
        if not ok:
            print(f"      esperado status={esperado!r} bloqueia={bloqueia}")
            print(f"      detalhe: {r['detalhe']}")
            falhas += 1
    for descricao, texto in CASOS_SEM_CITACAO:
        resultados = vc.verificar(texto, base)
        ok = len(resultados) == 0
        print(f"{'ok   ' if ok else 'FALHA'} {descricao}: "
              f"{len(resultados)} citação(ões) extraída(s) (esperado 0)")
        falhas += 0 if ok else 1
    ok, detalhe = testar_contagem_tce(base)
    print(f"{'ok   ' if ok else 'FALHA'} contagem 117/19 TCE de 2026: {detalhe}")
    falhas += 0 if ok else 1
    total = len(CASOS) + len(CASOS_SEM_CITACAO) + 1
    print(f"\n{total - falhas}/{total} testes passaram.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
