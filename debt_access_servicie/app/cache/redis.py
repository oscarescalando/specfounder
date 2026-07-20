"""Caché Redis compartido (ADR-0003): tasa del día, factor aradial, validación de
token, blacklist de revocados y contadores de rate-limit.

Módulo ÚNICO de caché (espina): lo usan los clientes (tasa/aradial) y la seguridad
(token/blacklist/rate-limit). Serializa FactorResolution a JSON.
"""
from __future__ import annotations

import json
from decimal import Decimal
from typing import Literal

import redis.asyncio as redis

from ..clients.contracts import FactorResolution
from ..config import Settings

RateOrigin = Literal["db", "api"]

# Prefijos de clave de token: compartidos con los scripts sincrónicos (create/
# renew/revoke) para evitar divergencia caché↔BD entre runtime async y CLI sync.
TOKEN_VALID_PREFIX = "tokval:"
REVOKED_PREFIX = "revoked:"


def _fr_to_dict(fr: FactorResolution) -> dict:
    return {
        "aplica": fr.aplica,
        "tasa_aradial": str(fr.tasa_aradial) if fr.tasa_aradial is not None else None,
        "factor": str(fr.factor) if fr.factor is not None else None,
    }


def _fr_from_dict(d: dict) -> FactorResolution:
    return FactorResolution(
        aplica=bool(d["aplica"]),
        tasa_aradial=Decimal(d["tasa_aradial"]) if d.get("tasa_aradial") is not None else None,
        factor=Decimal(d["factor"]) if d.get("factor") is not None else None,
    )


class RedisCache:
    def __init__(self, settings: Settings):
        self.s = settings
        self._r = redis.from_url(settings.redis_url, decode_responses=True)

    @property
    def client(self) -> redis.Redis:  # para usos puntuales
        return self._r

    async def ping(self) -> bool:
        return bool(await self._r.ping())

    async def close(self) -> None:
        await self._r.aclose()

    # --- tasa del día (TTL diario) -----------------------------------------
    async def get_rate(self) -> Decimal | None:
        v = await self._r.get("rate:today")
        return Decimal(v) if v is not None else None

    async def set_rate(self, rate: Decimal) -> None:
        await self._r.set("rate:today", str(rate), ex=self.s.cache_rate_ttl)

    # --- factor aradial por motive (~10 min) -------------------------------
    async def get_aradial(self, motive_id: str | int) -> FactorResolution | None:
        v = await self._r.get(f"aradial:{motive_id}")
        return _fr_from_dict(json.loads(v)) if v is not None else None

    async def set_aradial(self, motive_id: str | int, fr: FactorResolution) -> None:
        await self._r.set(
            f"aradial:{motive_id}", json.dumps(_fr_to_dict(fr)), ex=self.s.cache_aradial_ttl
        )

    # --- validación de token (~30 s) ---------------------------------------
    async def get_token_valid(self, token_hash: str) -> bool | None:
        v = await self._r.get(f"{TOKEN_VALID_PREFIX}{token_hash}")
        if v is None:
            return None
        return v == "1"

    async def set_token_valid(self, token_hash: str, valid: bool) -> None:
        await self._r.set(
            f"{TOKEN_VALID_PREFIX}{token_hash}", "1" if valid else "0", ex=self.s.token_cache_ttl
        )

    async def invalidate_token(self, token_hash: str) -> None:
        await self._r.delete(f"{TOKEN_VALID_PREFIX}{token_hash}")

    # --- blacklist de revocados --------------------------------------------
    async def is_revoked(self, token_hash: str) -> bool:
        return bool(await self._r.exists(f"{REVOKED_PREFIX}{token_hash}"))

    async def revoke(self, token_hash: str) -> None:
        await self._r.set(f"{REVOKED_PREFIX}{token_hash}", "1", ex=self.s.token_blacklist_ttl)
        await self.invalidate_token(token_hash)

    # --- rate-limit (ventana fija) -----------------------------------------
    async def allow(self, key: str, limit: int, window_s: int = 60) -> bool:
        """INCR + EXPIRE(nx). Devuelve True si count <= limit."""
        async with self._r.pipeline(transaction=True) as pipe:
            pipe.incr(key)
            pipe.expire(key, window_s, nx=True)
            count, _ = await pipe.execute()
        return int(count) <= limit
