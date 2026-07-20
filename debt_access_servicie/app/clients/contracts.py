"""Contratos de datos compartidos entre `clients` y `domain`.

Estas dataclasses son la frontera ESTABLE que permite que los agentes de build
(clientes externos, cálculo, servicio) codifiquen en paralelo sin chocar.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal


@dataclass(frozen=True)
class RawConcept:
    """Concepto crudo ya parseado (amount → Decimal). `raw` conserva el resto."""

    concept_motive_id: str | None
    amount: Decimal
    raw: dict[str, Any]


@dataclass(frozen=True)
class RawNote:
    """Nota de cobro cruda (amount → Decimal)."""

    id: str
    amount: Decimal
    start_date: str | None
    end_date: str | None
    concepts: list[RawConcept]


@dataclass(frozen=True)
class ContractDebtResult:
    """Salida de getcontractdebt parseada. notes == [] cuando "Debt Not Exist"."""

    tiene_deuda: bool
    notes: list[RawNote]


@dataclass(frozen=True)
class ExchangeRate:
    """Tasa del día resuelta (Bs/USD) con origen para trazabilidad."""

    rate: Decimal
    origin: Literal["db", "api"]


@dataclass(frozen=True)
class FactorResolution:
    """Resolución del factor para un motive.

    - sin registro (0 filas) o recurrency != "Si": aplica=False, tasa_aradial/factor None.
    - aplica: tasa_aradial = rate del catálogo; factor = q6(tasa_aradial / tasa_del_día).
    - caída de la BD: el cliente NO construye esto; lanza FactorSourceUnavailableError.
    """

    aplica: bool
    tasa_aradial: Decimal | None  # rate del catálogo (tasa_factor en la salida)
    factor: Decimal | None        # ratio interno 6 dec; sólo si aplica
