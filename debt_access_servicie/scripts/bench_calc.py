"""Micro-benchmark del motor de cálculo (Python `decimal`).
Compara contra PHP `bcmath` (artisan debt:bench). Mismo workload de 4 notas.
"""
import sys, time
from decimal import Decimal

sys.path.insert(0, ".")
from app.config import get_settings
from app.clients.contracts import RawConcept, RawNote, ExchangeRate, FactorResolution
from app.domain.calc import assemble

s = get_settings()
rate = ExchangeRate(rate=Decimal("709.6935"), origin="db")


def note(nid: str, amt: str, motive: str, nconcepts: int) -> RawNote:
    return RawNote(
        id=nid,
        amount=Decimal(amt),
        start_date="2026-07-01",
        end_date="2026-07-31",
        concepts=[
            RawConcept(concept_motive_id=motive, amount=Decimal(amt),
                       raw={"concept_name": "X", "concept_motive_id": motive, "amount": amt})
            for _ in range(nconcepts)
        ],
    )


# 4 notas como el contrato 176 real: 3 con factor (motive 41), 1 sin (motive 999).
notes = [
    note("1", "50.0000", "41", 1),
    note("2", "245.0000", "41", 6),
    note("3", "18.0000", "999", 6),
    note("4", "86.1290", "41", 6),
]
factors = {"41": FactorResolution(True, Decimal("634"), Decimal("0.893343"))}  # 999 ausente → no aplica

N = 20000
# calentamiento
for _ in range(500):
    assemble(notes, rate, factors, s)

t0 = time.perf_counter()
for _ in range(N):
    assemble(notes, rate, factors, s)
dt = time.perf_counter() - t0

print(f"Python decimal: {N} iter en {dt:.3f}s = {dt / N * 1e6:.2f} us/op, {N / dt:.0f} op/s")
