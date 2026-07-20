"""Suite de conformidad (ADR-0001): casos dorados en JSON neutral.

El runner construye las entradas (notas parseadas + tasa + resolución aradial),
ejecuta `domain.calc` y verifica los anclajes (`assertions`) verificados a mano.
La MISMA suite la correrá Laravel para garantizar paridad (SC-1).

Uso:
    python conformance/run.py            # evalúa y verifica todos los casos
    python conformance/run.py --dump     # además imprime la salida completa calculada
"""
from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.clients.contracts import ExchangeRate, FactorResolution, RawConcept, RawNote
from app.config import Settings, get_settings
from app.constants import ARADIAL_RECURRENCY_YES
from app.domain.calc import assemble, compute_factor

CASES_DIR = Path(__file__).resolve().parent / "cases"


# --- constructores desde JSON ----------------------------------------------
def _build_notes(raw_notes: list[dict]) -> list[RawNote]:
    notes: list[RawNote] = []
    for rn in raw_notes:
        concepts = [
            RawConcept(
                concept_motive_id=(
                    str(c["concept_motive_id"]) if c.get("concept_motive_id") is not None else None
                ),
                amount=Decimal(str(c.get("amount", "0"))),
                raw=dict(c),
            )
            for c in rn.get("concepts", [])
        ]
        notes.append(
            RawNote(
                id=str(rn["id"]),
                amount=Decimal(str(rn["amount"])),
                start_date=rn.get("start_date"),
                end_date=rn.get("end_date"),
                concepts=concepts,
            )
        )
    return notes


def _build_factors(aradial: dict, tasa_del_dia: Decimal, settings: Settings) -> dict[str, FactorResolution]:
    out: dict[str, FactorResolution] = {}
    for motive, info in aradial.items():
        if info.get("recurrency") == ARADIAL_RECURRENCY_YES and info.get("rate") not in (None, ""):
            tasa_aradial = Decimal(str(info["rate"]))
            out[motive] = FactorResolution(
                aplica=True,
                tasa_aradial=tasa_aradial,
                factor=compute_factor(tasa_aradial, tasa_del_dia, settings),
            )
        else:
            out[motive] = FactorResolution(aplica=False, tasa_aradial=None, factor=None)
    return out


def evaluate(case: dict, settings: Settings) -> tuple[dict, dict[str, str | None]]:
    """Devuelve (respuesta calculada como dict, factores internos por motive)."""
    rate = ExchangeRate(
        rate=Decimal(str(case["input"]["tasa_del_dia"])),
        origin=case["input"].get("rate_origin", "db"),
    )
    notes = _build_notes(case["input"]["notes"])
    factors = _build_factors(case["input"].get("aradial", {}), rate.rate, settings)
    settings.round_mode = case.get("round_mode", settings.round_mode)
    response = assemble(notes, rate, factors, settings)
    computed = json.loads(response.model_dump_json())
    factors_out = {
        m: (str(fr.factor) if fr.factor is not None else None) for m, fr in factors.items()
    }
    return computed, factors_out


def _resolve(computed: dict, factors: dict, path: str):
    if path.startswith("factor."):
        return factors.get(path[len("factor.") :])
    cur: object = computed
    for part in path.split("."):
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]  # type: ignore[index]
    return cur


def check_assertions(case: dict, computed: dict, factors: dict) -> list[str]:
    errors: list[str] = []
    for a in case.get("assertions", []):
        path, expected = a["path"], a["equals"]
        got = _resolve(computed, factors, path)
        if got != expected:
            errors.append(f"{case['name']} :: {path}: esperado {expected!r}, obtenido {got!r}")
    return errors


def load_cases() -> list[dict]:
    cases = [json.loads(p.read_text()) for p in CASES_DIR.glob("*.json")]
    return sorted(cases, key=lambda c: c["name"])


def main(argv: list[str]) -> int:
    dump = "--dump" in argv
    settings = get_settings()
    all_errors: list[str] = []
    for case in load_cases():
        computed, factors = evaluate(case, settings)
        errors = check_assertions(case, computed, factors)
        status = "OK " if not errors else "FAIL"
        print(f"[{status}] {case['name']}  (round_mode={case.get('round_mode', settings.round_mode)})")
        if errors:
            all_errors.extend(errors)
        if dump:
            print(json.dumps(computed, indent=2, ensure_ascii=False))
    if all_errors:
        print("\n".join(all_errors), file=sys.stderr)
        return 1
    print("\nTodos los casos de conformidad pasan.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
