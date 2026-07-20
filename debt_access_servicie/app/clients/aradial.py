"""Resolución del factor del catálogo Aradial (BD `mivnet4.aradial_services`, RO).

Cache → BD. NO hay fuente de respaldo: la BD es la única fuente del factor.

Reglas (SPEC + ADR-0004):
  - Caché por motive (`aradial:{motive_id}`, TTL 10 min): FactorResolution completo.
  - 0 filas / `recurrency != "Si"` / `rate` vacío → `FactorResolution(aplica=False,
    tasa_aradial=None, factor=None)`. NO es error; se usan montos originales.
  - Aplica: `tasa_aradial = rate` (catálogo) y
    `factor = compute_factor(tasa_aradial, tasa_del_dia, settings)` (6 dec).
  - Excepción de BD (conn/timeout, distinta de "sin registro") →
    `FactorSourceUnavailableError` (503).

`motive_id` llega como str ("41"); la columna ORM está mapeada como BigInteger,
por lo que se castea a int para la consulta. Un motive no numérico se trata como
"no aplica" (no puede matchear el catálogo) y se cachea.
"""
from __future__ import annotations

import time
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.exc import DBAPIError, TimeoutError as SATimeoutError
from sqlalchemy.ext.asyncio import async_sessionmaker

from ..config import Settings
from ..constants import ARADIAL_RECURRENCY_YES
from ..db.models import AradialService
from ..decimals import to_decimal
from ..domain.calc import compute_factor
from ..errors import FactorSourceUnavailableError
from ..logging_setup import get_logger
from .contracts import FactorResolution

if TYPE_CHECKING:
    from ..cache.redis import RedisCache


class AradialClient:
    """Resuelve el `FactorResolution` de un motive desde el catálogo Aradial."""

    def __init__(
        self,
        aradial_sessionmaker: async_sessionmaker,
        cache: "RedisCache",
        settings: Settings,
    ):
        self._sm = aradial_sessionmaker
        self._cache = cache
        self._s = settings
        self._log = get_logger("clients.aradial")

    async def resolve(
        self, motive_id: str, tasa_del_dia: Decimal
    ) -> FactorResolution:
        # 1. Caché ----------------------------------------------------------
        cached = await self._cache.get_aradial(motive_id)
        if cached is not None:
            self._log.info(
                "factor aradial desde caché",
                motive_id=motive_id,
                aplica=cached.aplica,
            )
            return cached

        # motive no numérico → no puede matchear el catálogo (BigInteger).
        try:
            motive_int = int(motive_id)
        except (TypeError, ValueError):
            self._log.warning("motive_id no numérico, no aplica factor", motive_id=motive_id)
            fr = FactorResolution(aplica=False, tasa_aradial=None, factor=None)
            await self._cache.set_aradial(motive_id, fr)
            return fr

        # 2. BD -------------------------------------------------------------
        t0 = time.monotonic()
        try:
            async with self._sm() as session:
                stmt = select(
                    AradialService.recurrency, AradialService.rate
                ).where(AradialService.concept_motive_id == motive_int)
                row = (await session.execute(stmt)).first()
        except (DBAPIError, SATimeoutError, OSError) as exc:
            latency_ms = int((time.monotonic() - t0) * 1000)
            self._log.error(
                "BD aradial indisponible",
                motive_id=motive_id,
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            raise FactorSourceUnavailableError(
                "No se pudo consultar el catálogo aradial",
                motive_id=motive_id,
            )

        latency_ms = int((time.monotonic() - t0) * 1000)

        # 3. Resolución -----------------------------------------------------
        if row is None:
            self._log.info(
                "aradial sin registro para el motive",
                motive_id=motive_id,
                latency_ms=latency_ms,
            )
            fr = FactorResolution(aplica=False, tasa_aradial=None, factor=None)
        else:
            recurrency, rate_str = row[0], row[1]
            if recurrency != ARADIAL_RECURRENCY_YES or not rate_str:
                self._log.info(
                    "aradial no recurre o sin rate, no aplica factor",
                    motive_id=motive_id,
                    recurrency=recurrency,
                    has_rate=bool(rate_str),
                    latency_ms=latency_ms,
                )
                fr = FactorResolution(aplica=False, tasa_aradial=None, factor=None)
            else:
                tasa_aradial = to_decimal(rate_str)
                factor = compute_factor(tasa_aradial, tasa_del_dia, self._s)
                self._log.info(
                    "factor aradial resuelto",
                    motive_id=motive_id,
                    tasa_aradial=str(tasa_aradial),
                    factor=str(factor),
                    latency_ms=latency_ms,
                )
                fr = FactorResolution(
                    aplica=True, tasa_aradial=tasa_aradial, factor=factor
                )

        await self._cache.set_aradial(motive_id, fr)
        return fr
