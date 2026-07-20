"""Helpers síncronos compartidos por los scripts CLI de tokens (create/renew/
revoke) y por sus tests. Usan el engine SYNC (`db_sync_tokens_url`) y Redis
best-effort, igual que scripts/seed_tokens.py, SIN tocar el admin async.

Mismas invariantes que el runtime async (app.api.admin):
- el token plano nunca se persiste (sólo su HMAC-SHA256),
- rotación «un token vigente por consumer» al crear,
- invalidación de caché (blacklist revoked / validez tokval) tras cada mutación.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import redis as _redis_sync
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool

from .cache.redis import REVOKED_PREFIX, TOKEN_VALID_PREFIX
from .config import Settings
from .db.session import _dialect_of


def now_naive_utc() -> datetime:
    """UTC sin tzinfo, para escribir en columnas DateTime (naive), como en admin."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso(dt: datetime | None) -> str | None:
    """ISO-8601 en UTC con sufijo 'Z'. None permanece None."""
    if dt is None:
        return None
    aware = dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    return aware.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sync_engine(settings: Settings) -> Engine:
    """Engine síncrono para la BD de tokens (Alembic/scripts), consciente del dialecto."""
    url = settings.db_sync_tokens_url
    if _dialect_of(url) == "sqlite":
        # SQLite ignora pool_pre_ping; in-memory necesita StaticPool para compartir.
        kwargs: dict[str, Any] = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url:
            kwargs["poolclass"] = StaticPool
        return create_engine(url, future=True, **kwargs)
    return create_engine(url, pool_pre_ping=True, future=True)


def _client(settings: Settings) -> _redis_sync.Redis:
    return _redis_sync.Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=0.5,
        socket_timeout=0.5,
    )


def cache_blacklist(settings: Settings, token_hash: str) -> bool:
    """Best-effort: mete el hash en la blacklist (TTL configurado) y borra la
    validez cacheada. Si Redis no está disponible, retorna False sin romper."""
    try:
        r = _client(settings)
        r.set(f"{REVOKED_PREFIX}{token_hash}", "1", ex=settings.token_blacklist_ttl)
        r.delete(f"{TOKEN_VALID_PREFIX}{token_hash}")
        return True
    except Exception:  # noqa: BLE001  (Redis es opcional en CLI)
        return False


def cache_invalidate(settings: Settings, token_hash: str) -> bool:
    """Best-effort: borra la validez cacheada para que el próximo /debt re-evalúe."""
    try:
        r = _client(settings)
        r.delete(f"{TOKEN_VALID_PREFIX}{token_hash}")
        return True
    except Exception:  # noqa: BLE001  (Redis es opcional en CLI)
        return False
