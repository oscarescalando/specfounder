"""Cliente de la API externa `getexchangerate` (fuente de respaldo de la tasa).

GET `getexchangerate_url` → `{data:{exchange:{rate:"709.6935",...}}}`.

Es la fuente ALTERNATIVA del RateResolver (origen="api"). Por eso, cualquier
fallo (timeout/conn/5xx/4xx/malformado) se traduce en `RateUnavailableError`
(503): el orquestador ya intentó la BD antes y ésta es la última opción.

`amount`/`rate` se parsea con `to_decimal` (nunca float).
"""
from __future__ import annotations

import time

import httpx

from ..config import Settings
from ..decimals import to_decimal
from ..errors import RateUnavailableError
from ..logging_setup import get_logger
from .contracts import ExchangeRate
from .http import request_with_retry


class ExchangeRateApiClient:
    """Obtiene la tasa del día desde la API `getexchangerate`. origen="api"."""

    def __init__(self, http: httpx.AsyncClient, settings: Settings):
        self._http = http
        self._s = settings
        self._log = get_logger("clients.exchangerate")

    async def get_today(self) -> ExchangeRate:
        url = self._s.getexchangerate_url
        t0 = time.monotonic()

        try:
            resp = await request_with_retry(
                self._http,
                "GET",
                url,
                headers={"Accept": "application/json"},
                timeout=self._s.getexchangerate_timeout,
                retries=2,
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            latency_ms = int((time.monotonic() - t0) * 1000)
            self._log.error(
                "API de tasa indisponible",
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            raise RateUnavailableError(
                "No se pudo contactar con la API de tasa",
                source="api",
            )

        latency_ms = int((time.monotonic() - t0) * 1000)

        if resp.status_code >= 400:
            self._log.error(
                "API de tasa respondió con error HTTP",
                status=resp.status_code,
                latency_ms=latency_ms,
            )
            raise RateUnavailableError(
                "La API de tasa respondió con error",
                source="api",
                status=resp.status_code,
            )

        try:
            payload = resp.json()
            rate_raw = payload["data"]["exchange"]["rate"]
        except (ValueError, KeyError, TypeError) as exc:
            self._log.error(
                "respuesta de tasa malformada",
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            raise RateUnavailableError(
                "Respuesta de tasa malformada",
                source="api",
            )

        rate = to_decimal(rate_raw)
        self._log.info(
            "tasa obtenida vía API",
            rate=str(rate),
            status=resp.status_code,
            latency_ms=latency_ms,
        )
        return ExchangeRate(rate=rate, origin="api")
