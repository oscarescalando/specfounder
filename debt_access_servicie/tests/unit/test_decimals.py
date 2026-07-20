"""Tests unitarios puros para `app.decimals` (SC-1, ADR-0001).

Verifica cuantización truncada vs. redondeada, parseo seguro y salida canónica
sin notación científica. Sin BD, sin Redis, sin I/O.
"""
from __future__ import annotations

from decimal import Decimal

from app.decimals import q4, q6, to_decimal, to_str


# --- q4 / cuantización a 4 decimales ----------------------------------------
def test_q4_trunca_hacia_abajo(settings):
    """45.27115 con ROUND_DOWN → 45.2711 (descarta el 5)."""
    settings.round_mode = "truncate"
    assert q4(Decimal("45.27115"), settings) == Decimal("45.2711")


def test_q4_redondea_half_up(settings):
    """45.27115 con ROUND_HALF_UP → 45.2712 (el 5 sube)."""
    settings.round_mode = "round"
    assert q4(Decimal("45.27115"), settings) == Decimal("45.2712")


# --- q6 / cuantización a 6 decimales ----------------------------------------
def test_q6_trunca_factor(settings):
    """0.8933439 truncado a 6 dec → 0.893343 (valor real del factor 634/709.6935)."""
    settings.round_mode = "truncate"
    assert q6(Decimal("0.8933439"), settings) == Decimal("0.893343")


# --- to_decimal: parse seguro ----------------------------------------------
def test_to_decimal_preserva_escala_del_string():
    d = to_decimal("50.0000")
    assert d == Decimal("50.0000")
    # == ignora ceros; por eso verificamos también la representación (escala)
    assert str(d) == "50.0000"


def test_to_decimal_none_es_cero():
    assert to_decimal(None) == Decimal("0")
    assert to_decimal(None) == 0


def test_to_decimal_vacio_es_cero():
    assert to_decimal("") == Decimal("0")
    assert to_decimal("") == 0


def test_to_decimal_pasa_decimal_sin_tocar():
    original = Decimal("12.3450")
    assert to_decimal(original) is original


def test_to_decimal_numérico_a_decimal():
    # un entero python → Decimal sin pasar por float
    assert to_decimal(7) == Decimal("7")


# --- to_str: salida canónica ------------------------------------------------
def test_to_str_preserva_escala_sin_notacion_cientifica():
    assert to_str(Decimal("31700.0000")) == "31700.0000"


def test_to_str_no_usa_notacion_cientifica_para_valores_grandes():
    # Decimal en forma exponencial → string plano, sin 'E'
    s = to_str(Decimal("1E+4"))
    assert s == "10000"
    assert "E" not in s.upper()
