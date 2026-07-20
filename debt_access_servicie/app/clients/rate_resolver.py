"""Resolución de la tasa del día con cadena fail-safe: cache → BD → API.

Orden (SPEC):
  1. Caché Redis (`rate:today`): si hay, se devuelve sin tocar fuentes.
  2. BD `caja_v2.exchange_rate_responses` (origen="db"): fila de hoy (CURDATE),
     última por id. Si hay, se cachea y se devuelve.
  3. API `getexchangerate` (origen="api", delega en `ExchangeRateApiClient`):
     fallback si la BD no tiene fila de hoy o falla la conexión.

Si AMBAS fuentes (BD + API) fallan → `RateUnavailableError` (503).

Origen y trazabilidad: `ExchangeRate.origin` es Literal["db","api"] y se usa sólo
para observabilidad (no participa en el cálculo). La espina `RedisCache.set_rate`
guarda únicamente el Decimal; para preservar el origen real en caché se guarda un
valor paralelo `rate:today:origin` (mismo TTL) a través de `cache.client` (uso
puntual explícito de la espina). Si esa clave faltase (p. ej. cache frío
parcial), se asume "db".
"""
from __future__ import annotations

import time
from typing import TYPE_CHECKING

from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError, TimeoutError as SATimeoutError
from sqlalchemy.ext.asyncio import async_sessionmaker

from ..config import Settings
from ..db.models import ExchangeRateResponse
from ..errors import RateUnavailableError
from ..logging_setup import get_logger
from .contracts import ExchangeRate
from .exchangerate import ExchangeRateApiClient

if TYPE_CHECKING:
    from ..cache.redis import RedisCache


class RateResolver:
    """Resuelve la tasa del día: caché → BD → API. 503 si ambas fuentes fallan."""

    def __init__(
        self,
        rate_sessionmaker: async_sessionmaker,
        api: ExchangeRateApiClient,
        cache: "RedisCache",
        settings: Settings,
    ):
        self._sm = rate_sessionmaker
        self._api = api
        self._cache = cache
        self._s = settings
        self._log = get_logger("clients.rate_resolver")

    async def resolve_today(self) -> ExchangeRate:
        # 1. Caché ----------------------------------------------------------
        cached = await self._cache.get_rate()
        if cached is not None:
            origin = await self._cached_origin()
            self._log.info("tasa desde caché", rate=str(cached), origin=origin)
            return ExchangeRate(rate=cached, origin=origin)

        # 2. BD (origen="db") ----------------------------------------------
        from_db = await self._from_db()
        if from_db is not None:
            await self._persist_cache(from_db)
            self._log.info("tasa resuelta vía BD", rate=str(from_db.rate), origin="db")
            return from_db

        # 3. API (origen="api") — último recurso ---------------------------
        try:
            from_api = await self._api.get_today()
        except RateUnavailableError as exc:
            self._log.error(
                "BD y API de tasa fallaron",
                bd_empty=from_db is None,
                error=exc.code,
            )
            raise RateUnavailableError(
                "No se pudo obtener la tasa del día (BD y API fallaron)",
                source="all",
            )

        await self._persist_cache(from_api)
        self._log.info("tasa resuelta vía API", rate=str(from_api.rate), origin="api")
        return from_api

    # --- BD ---------------------------------------------------------------
    async def _from_db(self) -> ExchangeRate | None:
        """Devuelve la tasa de hoy desde la BD, o None si no hay fila / falla.

        Un fallo de conexión (no "sin fila") se traga y devuelve None para que el
        orquestador caiga al fallback de API; se registra como advertencia.
        """
        t0 = time.monotonic()
        try:
            async with self._sm() as session:
                stmt = (
                    select(ExchangeRateResponse)
                    .where(ExchangeRateResponse.date == func.curdate())
                    .order_by(ExchangeRateResponse.id.desc())
                    .limit(1)
                )
                row = await session.scalar(stmt)
        except (DBAPIError, SATimeoutError, OSError) as exc:
            latency_ms = int((time.monotonic() - t0) * 1000)
            self._log.warning(
                "BD de tasa falló, fallback a API",
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            return None

        latency_ms = int((time.monotonic() - t0) * 1000)
        if row is None:
            self._log.info(
                "BD de tasa sin fila para hoy, fallback a API",
                latency_ms=latency_ms,
            )
            return None

        self._log.info(
            "fila de tasa leída de BD",
            rate=str(row.rate),
            row_id=row.id,
            latency_ms=latency_ms,
        )
        return ExchangeRate(rate=row.rate, origin="db")

    # --- Caché auxiliar ---------------------------------------------------
    async def _persist_cache(self, rate: ExchangeRate) -> None:
        """Cachea la tasa (Decimal) y el origen paralelo, mismo TTL."""
        await self._cache.set_rate(rate.rate)
        await self._cache.client.set(
            "rate:today:origin", rate.origin, ex=self._s.cache_rate_ttl
        )

    async def _cached_origin(self) -> str:
        v = await self._cache.client.get("rate:today:origin")
        return v if v in ("db", "api") else "db"
