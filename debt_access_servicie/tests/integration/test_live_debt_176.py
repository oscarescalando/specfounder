"""Integración en vivo con `contract_id=176` y los caminos de auth (SC-1/SC-4).

Requiere: migración aplicada + `make seed` (tokens de prueba) + MySQL/Redis/API
alcanzables. Se salta automáticamente si faltan dependencias (ver conftest).
"""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("client")

VALID = {"Authorization": "Bearer dev-token-valid-0001"}


def test_debt_176_happy_path(client):
    r = client.get("/debt/176", headers=VALID)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["tiene_deuda"] is True
    assert d["totales"]["tasa_del_dia"] == "709.6935"
    # anclas verificadas a mano (nota 4695647, motive 41 → aradial rate 634)
    nota = next(n for n in d["detalles"] if n["id"] == "4695647")
    assert nota["monto_original"] == "50.0000"
    assert nota["monto_factorizado"] == "44.6671"
    assert nota["IGTF_original"] == "1.5000"
    assert nota["IGTF_factorizado"] == "1.3400"
    assert nota["aplica_factor"] is True
    assert nota["tasa_factor"] == "634"
    assert nota["monto_en_bs"] == "31699.9505"
    assert nota["monto_en_bs_base"] == "31700.0000"
    # el concepto hereda el factor
    assert nota["concepts"][0]["monto_factorizado"] == "44.6671"
    # totales == suma de detalles (invariante)
    assert d["totales"]["total_monto_original"] == _sum(d["detalles"], "monto_original")


def test_debt_not_exist(client):
    r = client.get("/debt/999999999", headers=VALID)
    assert r.status_code == 200
    body = r.json()
    assert body["tiene_deuda"] is False
    assert body["detalles"] == []
    assert body["totales"]["total_monto_original"] == "0.0000"
    assert body["totales"]["tasa_del_dia"] == "709.6935"


def test_no_token_401(client):
    assert client.get("/debt/176").status_code == 401


def test_expired_token_401(client):
    r = client.get("/debt/176", headers={"Authorization": "Bearer dev-token-expired-0002"})
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "TOKEN_EXPIRED"


def test_revoked_token_401(client):
    r = client.get("/debt/176", headers={"Authorization": "Bearer dev-token-revoked-0003"})
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "TOKEN_REVOKED"


def test_validation_error_422(client):
    r = client.get("/debt/abc", headers=VALID)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "VALIDATION_ERROR"


def _sum(detalles, field):
    from decimal import Decimal

    return str(sum((Decimal(n[field]) for n in detalles), Decimal("0")))
