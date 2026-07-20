"""Cálculo de la transformación de deuda (SPEC §3). Puro: sin I/O, aritmética decimal.

Orden de truncado CRÍTICO: factor (6 dec) se trunca ANTES de multiplicar;
factorizado (4 dec); monto_en_bs reutiliza el factorizado ya truncado.
Por eso monto_en_bs y monto_en_bs_base pueden diferir en céntimos (dictado por SPEC).
"""
from __future__ import annotations

from decimal import Decimal

from ..clients.contracts import ExchangeRate, FactorResolution, RawNote
from ..config import Settings
from ..constants import IGTF_RATE
from ..decimals import q4, q6, to_str
from .schemas import DebtResponse, DetalleNota, Totales


def resolve_motive(note: RawNote) -> str | None:
    """Primer `concept_motive_id` válido (no None/''/'0'). None => no aplica."""
    for c in note.concepts:
        mid = (c.concept_motive_id or "").strip()
        if mid and mid != "0":
            return mid
    return None


def compute_factor(tasa_aradial: Decimal, tasa_del_dia: Decimal, settings: Settings) -> Decimal:
    """factor = tasa_aradial / tasa_del_día → 6 dec (truncado por defecto)."""
    return q6(tasa_aradial / tasa_del_dia, settings)


def compute_note(
    note: RawNote, rate: ExchangeRate, fr: FactorResolution, settings: Settings
) -> DetalleNota:
    amount = note.amount
    tasa_dia = rate.rate

    if fr.aplica and fr.tasa_aradial is not None and fr.factor is not None:
        factor = fr.factor  # ya truncado a 6 dec
        monto_factorizado = q4(factor * amount, settings)
        monto_en_bs = q4(monto_factorizado * tasa_dia, settings)
        monto_en_bs_base = q4(amount * fr.tasa_aradial, settings)  # tasa_factor = aradial
        tasa_factor_out = to_str(fr.tasa_aradial)
        concepts = [
            dict(c.raw, monto_factorizado=to_str(q4(factor * c.amount, settings)))
            for c in note.concepts
        ]
    else:
        monto_factorizado = amount
        monto_en_bs = q4(amount * tasa_dia, settings)
        monto_en_bs_base = monto_en_bs
        tasa_factor_out = None
        concepts = [dict(c.raw, monto_factorizado=None) for c in note.concepts]

    igtf_original = q4(amount * IGTF_RATE, settings)
    igtf_factorizado = q4(monto_factorizado * IGTF_RATE, settings)

    return DetalleNota(
        id=note.id,
        monto_original=to_str(amount),
        monto_factorizado=to_str(monto_factorizado),
        IGTF_original=to_str(igtf_original),
        IGTF_factorizado=to_str(igtf_factorizado),
        aplica_factor=fr.aplica,
        tasa_del_dia=to_str(tasa_dia),
        tasa_factor=tasa_factor_out,
        monto_en_bs=to_str(monto_en_bs),
        monto_en_bs_base=to_str(monto_en_bs_base),
        start_date=note.start_date,
        end_date=note.end_date,
        concepts=concepts,
    )


def _sum_field(detalles: list[DetalleNota], field_name: str) -> Decimal:
    """Suma un campo monetario (str) de los detalles → Decimal (4 dec)."""
    return sum((Decimal(getattr(d, field_name)) for d in detalles), Decimal("0"))


def assemble(
    notes: list[RawNote],
    rate: ExchangeRate,
    factor_by_motive: dict[str, FactorResolution],
    settings: Settings,
) -> DebtResponse:
    # "Debt Not Exist" → 200 con totales en cero, detalles [], tiene_deuda False
    if not notes:
        zero = to_str(q4(Decimal("0"), settings))
        return DebtResponse(
            tiene_deuda=False,
            totales=Totales(
                total_monto_original=zero,
                total_monto_factorizado=zero,
                total_IGTF_original=zero,
                total_IGTF_factorizado=zero,
                tasa_del_dia=to_str(rate.rate),
                tasa_factor=None,
                total_monto_en_bs=zero,
                total_monto_en_bs_base=zero,
            ),
            detalles=[],
        )

    detalles: list[DetalleNota] = []
    for n in notes:
        motive = resolve_motive(n)
        fr = factor_by_motive.get(motive) if motive else None
        if fr is None:
            fr = FactorResolution(aplica=False, tasa_aradial=None, factor=None)
        detalles.append(compute_note(n, rate, fr, settings))

    # totales.tasa_factor sólo si TODAS las notas comparten (aplica, tasa_factor) y todas aplican
    signatures = {(d.aplica_factor, d.tasa_factor) for d in detalles}
    all_apply = all(d.aplica_factor for d in detalles)
    tasa_factor_total = (
        detalles[0].tasa_factor
        if len(signatures) == 1 and all_apply and detalles[0].tasa_factor
        else None
    )

    totales = Totales(
        total_monto_original=to_str(_sum_field(detalles, "monto_original")),
        total_monto_factorizado=to_str(_sum_field(detalles, "monto_factorizado")),
        total_IGTF_original=to_str(_sum_field(detalles, "IGTF_original")),
        total_IGTF_factorizado=to_str(_sum_field(detalles, "IGTF_factorizado")),
        tasa_del_dia=to_str(rate.rate),
        tasa_factor=tasa_factor_total,
        total_monto_en_bs=to_str(_sum_field(detalles, "monto_en_bs")),
        total_monto_en_bs_base=to_str(_sum_field(detalles, "monto_en_bs_base")),
    )
    return DebtResponse(tiene_deuda=True, totales=totales, detalles=detalles)
