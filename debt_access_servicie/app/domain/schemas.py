"""Esquemas de salida (pydantic v2). Montos como `str` (paridad + precisión)."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DetalleNota(BaseModel):
    """Una nota de cobro transformada."""

    id: str
    monto_original: str
    monto_factorizado: str
    IGTF_original: str
    IGTF_factorizado: str
    aplica_factor: bool
    tasa_del_dia: str
    tasa_factor: str | None = None  # tasa del catálogo aradial; None si no aplica
    monto_en_bs: str
    monto_en_bs_base: str
    start_date: str | None = None
    end_date: str | None = None
    concepts: list[dict[str, Any]] = Field(default_factory=list)


class Totales(BaseModel):
    """Sumatoria de todas las notas. tasa_factor sólo si todas comparten factor."""

    total_monto_original: str
    total_monto_factorizado: str
    total_IGTF_original: str
    total_IGTF_factorizado: str
    tasa_del_dia: str
    tasa_factor: str | None = None
    total_monto_en_bs: str
    total_monto_en_bs_base: str


class DebtResponse(BaseModel):
    tiene_deuda: bool
    totales: Totales
    detalles: list[DetalleNota]


# --- Admin / tokens ---------------------------------------------------------
class TokenCreate(BaseModel):
    consumer_name: str
    origin_type: str = "external"  # internal | external
    expires_in_days: int = 365


class TokenCreated(BaseModel):
    id: int
    consumer_id: int
    consumer_name: str
    token: str  # sólo se devuelve una vez al crear
    expires_at: str
    created_at: str


class TokenView(BaseModel):
    id: int
    consumer_id: int
    consumer_name: str
    token_hash: str
    is_active: bool
    expires_at: str
    revoked_at: str | None = None
    created_at: str


class TokenPatch(BaseModel):
    expires_at: str | None = None
    is_active: bool | None = None
