"""Fixtures y paths para la suite de tests de debt_access_servicie.

Garantiza que `app` y `conformance` sean importables desde cualquier directorio
de lanzamiento de pytest, y expone factorías para construir los contratos de
datos (`RawConcept`, `RawNote`, `ExchangeRate`, `FactorResolution`) sin tocar BD
ni Redis. Los tests unitarios son puros.
"""
from __future__ import annotations

import sys
from decimal import Decimal
from pathlib import Path

import pytest

# --- sys.path: garantizar que la raíz del proyecto (donde vive `app/`) sea -----
# importable aunque pytest se lance desde otro CWD.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.clients.contracts import (  # noqa: E402  (import tras ajustar sys.path)
    ExchangeRate,
    FactorResolution,
    RawConcept,
    RawNote,
)
from app.config import Settings  # noqa: E402


# --- Configuración ----------------------------------------------------------
@pytest.fixture
def settings() -> Settings:
    """Instancia fresca de Settings (NO el singleton lru_cache de get_settings).

    `round_mode` es configurable por test: cada test lo asigna explícitamente
    (`settings.round_mode = "truncate" | "round"`) para no depender del `.env`.
    """
    return Settings()


# --- Factorías de contratos -------------------------------------------------
@pytest.fixture
def make_concept():
    """Construye un RawConcept con un `raw` mínimo y coherente."""

    def _make(concept_motive_id="41", amount="50.00", **extra):
        raw = {
            "concept_id": "1",
            "concept_name": "VNET 1 GIGA",
            "concept_motive_id": concept_motive_id,
            "amount": str(amount),
            "quantity": "1",
            "type": "debit",
            "currency_id": "840",
        }
        raw.update(extra)
        mid = str(concept_motive_id) if concept_motive_id is not None else None
        return RawConcept(
            concept_motive_id=mid,
            amount=Decimal(str(amount)),
            raw=raw,
        )

    return _make


@pytest.fixture
def make_note():
    """Construye un RawNote (id, amount, concepts, fechas)."""

    def _make(id="N1", amount="0", concepts=None, start_date=None, end_date=None):
        return RawNote(
            id=str(id),
            amount=Decimal(str(amount)),
            start_date=start_date,
            end_date=end_date,
            concepts=list(concepts) if concepts is not None else [],
        )

    return _make


@pytest.fixture
def make_rate():
    """Construye un ExchangeRate (Bs/USD)."""

    def _make(rate="709.6935", origin="db"):
        return ExchangeRate(rate=Decimal(str(rate)), origin=origin)

    return _make


@pytest.fixture
def make_factor_resolution():
    """Construye un FactorResolution.

    - Con factor: pasar `aplica=True`, `tasa_aradial` y `factor` (Decimal/str).
    - Sin factor: `aplica=False` (tasa_aradial/factor quedan en None).
    El `factor` se pasa ya computado/truncado — esta factoría es un constructor
    puro, no aplica lógica de cálculo.
    """

    def _make(*, aplica=False, tasa_aradial=None, factor=None):
        ta = Decimal(str(tasa_aradial)) if tasa_aradial is not None else None
        fa = Decimal(str(factor)) if factor is not None else None
        return FactorResolution(aplica=aplica, tasa_aradial=ta, factor=fa)

    return _make
