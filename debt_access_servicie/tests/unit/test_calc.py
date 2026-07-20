"""Tests unitarios puros para `app.domain.calc` (SPEC §3).

Cobertura:
- compute_factor / compute_note con factor (caso real contrato 176).
- compute_note sin factor (motive "0"/None o recurrency != "Si").
- resolve_motive: primer válido gana; vacíos/None/"0" se saltan.
- assemble: "Debt Not Exist" (notas vacías).
- tasa_factor condicional en totales (compartido vs. mixto).
- Invariante: totales == suma de detalles (parseando strings).

Sin BD, sin Redis. Valores verificados a mano y por la suite de conformidad.
"""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.domain.calc import assemble, compute_factor, compute_note, resolve_motive


# --- compute_factor ---------------------------------------------------------
def test_compute_factor_contrato_176(settings):
    """634 / 709.6935 truncado a 6 dec → 0.893343."""
    settings.round_mode = "truncate"
    factor = compute_factor(Decimal("634"), Decimal("709.6935"), settings)
    assert factor == Decimal("0.893343")


# --- compute_note con factor ------------------------------------------------
def test_compute_note_con_factor_contrato_176(
    settings, make_note, make_concept, make_rate, make_factor_resolution
):
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")
    note = make_note(
        id="4695647",
        amount="50.0000",
        concepts=[make_concept(concept_motive_id="41", amount="50.00")],
        start_date="2026-07-01",
        end_date="2026-07-31",
    )
    factor = compute_factor(Decimal("634"), Decimal("709.6935"), settings)
    fr = make_factor_resolution(aplica=True, tasa_aradial="634", factor=factor)

    d = compute_note(note, rate, fr, settings)

    assert d.id == "4695647"
    assert d.monto_original == "50.0000"
    assert d.monto_factorizado == "44.6671"          # 0.893343 * 50 truncado a 4
    assert d.IGTF_original == "1.5000"               # 50 * 0.03
    assert d.IGTF_factorizado == "1.3400"            # 44.6671 * 0.03 truncado
    assert d.aplica_factor is True
    assert d.tasa_del_dia == "709.6935"
    assert d.tasa_factor == "634"                    # = tasa_aradial del catálogo
    assert d.monto_en_bs == "31699.9505"             # 44.6671 * 709.6935 truncado
    assert d.monto_en_bs_base == "31700.0000"        # 50 * 634
    # el concepto interno también recibe monto_factorizado
    assert d.concepts[0]["monto_factorizado"] == "44.6671"
    assert d.start_date == "2026-07-01"
    assert d.end_date == "2026-07-31"


# --- compute_note sin factor ------------------------------------------------
@pytest.mark.parametrize(
    "motive",
    ["0", None, ""],
)
def test_compute_note_sin_factor_monto_factorizado_igual_original(
    settings, make_note, make_concept, make_rate, make_factor_resolution, motive
):
    """Sin factor (motive inválido o recurrency != "Si"): el monto no cambia."""
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")
    note = make_note(
        id="N1",
        amount="50.0000",
        concepts=[make_concept(concept_motive_id=motive, amount="50.00")],
    )
    fr = make_factor_resolution(aplica=False)  # sin factor

    d = compute_note(note, rate, fr, settings)

    assert d.monto_factorizado == "50.0000"          # == original
    assert d.tasa_factor is None
    assert d.aplica_factor is False
    assert d.monto_en_bs == "35484.6750"             # 50 * 709.6935
    assert d.monto_en_bs_base == "35484.6750"        # sin factor → idéntico
    assert d.monto_en_bs == d.monto_en_bs_base


# --- resolve_motive ---------------------------------------------------------
def test_resolve_motive_primer_valido_gana(settings, make_note, make_concept):
    note = make_note(
        concepts=[
            make_concept(concept_motive_id="", amount="10"),
            make_concept(concept_motive_id=None, amount="10"),
            make_concept(concept_motive_id="0", amount="10"),
            make_concept(concept_motive_id="41", amount="10"),
            make_concept(concept_motive_id="42", amount="10"),
        ]
    )
    assert resolve_motive(note) == "41"


def test_resolve_motive_todos_invalidos_devuelve_none(make_note, make_concept):
    note = make_note(
        concepts=[
            make_concept(concept_motive_id="", amount="10"),
            make_concept(concept_motive_id=None, amount="10"),
            make_concept(concept_motive_id="0", amount="10"),
        ]
    )
    assert resolve_motive(note) is None


def test_resolve_motive_sin_conceptos_devuelve_none(make_note):
    assert resolve_motive(make_note(concepts=[])) is None


# --- assemble: "Debt Not Exist" ---------------------------------------------
def test_assemble_deuda_inexistente(settings, make_rate):
    """assemble([], rate, {}) → 200 con totales en cero y la tasa del día."""
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")

    resp = assemble([], rate, {}, settings)

    assert resp.tiene_deuda is False
    assert resp.detalles == []
    t = resp.totales
    assert t.total_monto_original == "0.0000"
    assert t.total_monto_factorizado == "0.0000"
    assert t.total_IGTF_original == "0.0000"
    assert t.total_IGTF_factorizado == "0.0000"
    assert t.total_monto_en_bs == "0.0000"
    assert t.total_monto_en_bs_base == "0.0000"
    assert t.tasa_factor is None
    # la tasa del día SÍ se reporta aunque no haya deuda
    assert t.tasa_del_dia == "709.6935"


# --- tasa_factor condicional en totales -------------------------------------
def test_totales_tasa_factor_compartido(
    settings, make_note, make_concept, make_rate, make_factor_resolution
):
    """Dos notas con el MISMO factor → totales.tasa_factor presente."""
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")
    factor = compute_factor(Decimal("634"), Decimal("709.6935"), settings)
    fr = make_factor_resolution(aplica=True, tasa_aradial="634", factor=factor)
    notes = [
        make_note(id="A", amount="50.0000", concepts=[make_concept("41", "50.00")]),
        make_note(id="B", amount="50.0000", concepts=[make_concept("41", "50.00")]),
    ]

    resp = assemble(notes, rate, {"41": fr}, settings)

    assert resp.totales.tasa_factor == "634"
    assert all(det.tasa_factor == "634" for det in resp.detalles)


def test_totales_tasa_factor_mixto_es_none(
    settings, make_note, make_concept, make_rate, make_factor_resolution
):
    """Una nota con factor y otra sin → totales.tasa_factor None; cada nota lleva el suyo."""
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")
    factor = compute_factor(Decimal("634"), Decimal("709.6935"), settings)
    fr_apply = make_factor_resolution(aplica=True, tasa_aradial="634", factor=factor)
    notes = [
        make_note(id="A", amount="50.0000", concepts=[make_concept("41", "50.00")]),
        # motive "0" → resolve_motive None → no aplica factor
        make_note(id="B", amount="50.0000", concepts=[make_concept("0", "50.00")]),
    ]

    resp = assemble(notes, rate, {"41": fr_apply}, settings)

    assert resp.totales.tasa_factor is None
    assert resp.detalles[0].tasa_factor == "634"
    assert resp.detalles[1].tasa_factor is None


# --- Invariante: totales == suma de detalles --------------------------------
def test_invariante_totales_igual_suma_detalles(
    settings, make_note, make_concept, make_rate, make_factor_resolution
):
    """totales.total_* debe igualar la suma de los detalles (parseando strings)."""
    settings.round_mode = "truncate"
    rate = make_rate("709.6935")
    factor = compute_factor(Decimal("634"), Decimal("709.6935"), settings)
    fr = make_factor_resolution(aplica=True, tasa_aradial="634", factor=factor)
    notes = [
        make_note(id="A", amount="50.0000", concepts=[make_concept("41", "50.00")]),
        make_note(
            id="B",
            amount="245.0000",
            concepts=[
                make_concept("41", "50.00"),
                make_concept("41", "50.00"),
                make_concept("41", "50.00"),
                make_concept("41", "50.00"),
            ],
        ),
    ]

    resp = assemble(notes, rate, {"41": fr}, settings)

    campos = [
        "monto_original",
        "monto_factorizado",
        "IGTF_original",
        "IGTF_factorizado",
        "monto_en_bs",
        "monto_en_bs_base",
    ]
    for campo in campos:
        suma = sum(Decimal(getattr(d, campo)) for d in resp.detalles)
        total = Decimal(getattr(resp.totales, "total_" + campo))
        assert suma == total, f"totales.total_{campo} no cuadra con la suma de detalles"
