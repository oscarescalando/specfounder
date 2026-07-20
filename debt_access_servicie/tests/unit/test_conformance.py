"""Revalidación de la suite de conformidad (ADR-0001 / SC-1) vía pytest.

Importa `conformance.run` y, para cada caso dorado, ejecuta `evaluate` +
`check_assertions`. Esto vuelve a comprobar los anclajes verificados a mano
dentro de la misma corrida que el resto de tests unitarios.
"""
from __future__ import annotations

import conformance.run as conf


def test_suite_de_conformidad_pasa(settings):
    cases = conf.load_cases()
    assert cases, "no se cargó ningún caso de conformidad (¿directorio cases vacío?)"

    total_anclas = 0
    for case in cases:
        computed, factores = conf.evaluate(case, settings)
        errores = conf.check_assertions(case, computed, factores)
        total_anclas += len(case.get("assertions", []))
        assert not errores, (
            f"errores en el caso '{case['name']}':\n" + "\n".join(errores)
        )

    # sanity: la suite debe contener anclas reales (no es una verificación vacía)
    assert total_anclas > 0, "la suite no declaró ninguna aserción"
