"""Rate-limit por consumidor (SC-4): contador Redis de ventana fija (60 s).

Dos techos independientes (ambos deben cumplirse):
- por consumidor:  `rl:consumer:{id}`  ≤ `rate_limit_per_consumer_per_min`
- global servicio: `rl:global`         ≤ `rate_limit_global_per_min`

Orden: primero el techo por consumidor (throttle habitual, fallo rápido) y luego
el global (backstop de protección del servicio). El contador Redis vive en la
espina `cache/redis.py` (`allow(key, limit, window_s=60)` → INCR + EXPIRE(nx)).

Excedido cualquiera → `RateLimitExceededError` (429).
"""
from __future__ import annotations

from fastapi import Depends, Request

from ..auth.tokens import get_current_consumer
from ..cache.redis import RedisCache
from ..config import Settings
from ..db.models import Consumer
from ..errors import RateLimitExceededError

_WINDOW_S = 60  # ventana fija de un minuto


async def enforce_rate_limit(
    consumer: Consumer, cache: RedisCache, settings: Settings
) -> None:
    """Incrementa contadores y lanza 429 si excede por-consumidor o global."""
    # 1. techo por consumidor (más fino; fallo rápido en el caso común).
    consumer_ok = await cache.allow(
        f"rl:consumer:{consumer.id}",
        settings.rate_limit_per_consumer_per_min,
        window_s=_WINDOW_S,
    )
    if not consumer_ok:
        raise RateLimitExceededError()

    # 2. techo global del servicio (backstop).
    global_ok = await cache.allow(
        "rl:global",
        settings.rate_limit_global_per_min,
        window_s=_WINDOW_S,
    )
    if not global_ok:
        raise RateLimitExceededError()


async def rate_limit_dep(
    request: Request,
    consumer: Consumer = Depends(get_current_consumer),
) -> None:
    """Dependencia: autentica (get_current_consumer) y luego aplica el rate-limit.

    FastAPI resuelve primero `get_current_consumer` (valida token, 401 si falla)
    y después ejecuta este cuerpo (429 si excede). Orden correcto: autenticar
    antes de contabilizar.
    """
    cache: RedisCache = request.app.state.cache
    settings: Settings = request.app.state.settings
    await enforce_rate_limit(consumer, cache, settings)


__all__ = ["enforce_rate_limit", "rate_limit_dep"]
