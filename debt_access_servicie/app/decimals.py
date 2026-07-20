"""Aritmética decimal (stdlib). NUNCA float — preserva precisión (SC-1, ADR-0001)."""
from __future__ import annotations

from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

from .config import Settings


def _rounding(mode: str):
    return ROUND_HALF_UP if mode == "round" else ROUND_DOWN


def quantize(value: Decimal, places: int, settings: Settings) -> Decimal:
    """Trunca (ROUND_DOWN) o redondea (ROUND_HALF_UP) a `places` decimales."""
    quantum = Decimal(1).scaleb(-places)  # 10^-places  (0.0001, 0.000001)
    return value.quantize(quantum, rounding=_rounding(settings.round_mode))


def q4(value: Decimal, settings: Settings) -> Decimal:
    return quantize(value, DECIMALS_4, settings)


def q6(value: Decimal, settings: Settings) -> Decimal:
    return quantize(value, DECIMALS_6, settings)


def to_decimal(value) -> Decimal:
    """Parse seguro (string/num/None) a Decimal. Nunca usa float."""
    if isinstance(value, Decimal):
        return value
    if value is None or value == "":
        return Decimal("0")
    return Decimal(str(value))


def to_str(value: Decimal) -> str:
    """Salida canónica: string, sin notación científica, preservando escala."""
    return format(value, "f")


# Constantes de decimales (aquí para evitar import circular desde constants)
DECIMALS_4 = 4
DECIMALS_6 = 6
