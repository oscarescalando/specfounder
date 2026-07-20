#!/usr/bin/env python3
"""Sondeo de las 2 APIs externas para diagnóstico de conectividad.

IMPORTANTE: getcontractdebt debe llamarse con POST (la API real devuelve 405
para GET). El método se toma de settings.getcontractdebt_method (POST por defecto).

    getcontractdebt -> POST {"contract_id": 176}  (array de notas de cobro)
    getexchangerate -> GET                         ({data:{exchange:{rate}}})

Uso:  .venv/bin/python scripts/probe_api.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import httpx  # noqa: E402

from app.config import get_settings  # noqa: E402


def probe_contract_debt(client: httpx.Client, settings) -> None:
    method = settings.getcontractdebt_method  # "POST" por defecto
    payload = {"contract_id": 176}
    headers: dict[str, str] = {}
    if settings.getcontractdebt_auth_header and settings.getcontractdebt_auth_value:
        headers[settings.getcontractdebt_auth_header] = settings.getcontractdebt_auth_value

    print(f"[getcontractdebt] {method} {settings.getcontractdebt_url}")
    print(f"  payload={payload}")
    t0 = time.perf_counter()
    try:
        resp = client.request(
            method,
            settings.getcontractdebt_url,
            json=payload,
            headers=headers,
            timeout=settings.getcontractdebt_timeout,
        )
    except httpx.HTTPError as e:
        print(f"  ERROR de red: {e}")
        return
    dt = (time.perf_counter() - t0) * 1000
    print(f"  status={resp.status_code}  tiempo={dt:.0f} ms")

    if resp.status_code >= 400:
        print(f"  body: {resp.text[:300]}")
        return
    try:
        data = resp.json()
    except ValueError:
        print(f"  respuesta no-JSON: {resp.text[:300]}")
        return

    # getcontractdebt devuelve un array de notas (cada una: id, amount, concepts...)
    if isinstance(data, list):
        notes = data
    elif isinstance(data, dict):
        notes = data.get("notes", [])
    else:
        notes = []

    n = len(notes)
    print(f"  notas de cobro: {n}")
    if n and isinstance(notes[0], dict):
        first = notes[0]
        print(f"  primera nota -> id={first.get('id')}  amount={first.get('amount')}  "
              f"type={first.get('type')}")
    print("  (recordatorio: GET -> 405; usar POST)")


def probe_exchange_rate(client: httpx.Client, settings) -> None:
    print(f"\n[getexchangerate] GET {settings.getexchangerate_url}")
    t0 = time.perf_counter()
    try:
        resp = client.get(settings.getexchangerate_url, timeout=settings.getexchangerate_timeout)
    except httpx.HTTPError as e:
        print(f"  ERROR de red: {e}")
        return
    dt = (time.perf_counter() - t0) * 1000
    print(f"  status={resp.status_code}  tiempo={dt:.0f} ms")
    if resp.status_code >= 400:
        print(f"  body: {resp.text[:300]}")
        return
    try:
        data = resp.json()
    except ValueError:
        print(f"  respuesta no-JSON: {resp.text[:300]}")
        return

    rate = None
    src = None
    if isinstance(data, dict):
        d = data.get("data")
        ex = d.get("exchange") if isinstance(d, dict) else None
        if isinstance(ex, dict):
            rate = ex.get("rate")
            src = ex.get("name")
    print(f"  tasa: {rate}  (fuente: {src})")


def main() -> int:
    settings = get_settings()
    with httpx.Client() as client:
        probe_contract_debt(client, settings)
        probe_exchange_rate(client, settings)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
