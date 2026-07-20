"""Validación de token de consumidor en cada `GET /debt` (SPEC §2/§3, ADR-0002).

Flujo (respetar orden — la espina `cache/redis.py` y `security.py` exponen las
piezas):

1. Extraer `Authorization: Bearer <token>` (mal formado → TOKEN_INVALID).
2. `hash = hash_token(token, settings.token_pepper)` (HMAC-SHA256).
3. Blacklist Redis: `is_revoked(hash)` → TOKEN_REVOKED.
4. Caché de validez: `get_token_valid(hash)`:
     - `True`  → válido según caché; carga el `Consumer` y lo devuelve.
     - `False` → inválido según caché; se re-evalúa contra BD para emitir el
                 código preciso (EXPIRED/REVOKED/INVALID) en lugar de uno ciego.
     - `None`  → miss; cae al paso 5.
5. Consulta BD por `token_hash` (join `Token` + `Consumer`) y aplica reglas:
     - no existe            → TOKEN_INVALID
     - `expires_at < now`    → TOKEN_EXPIRED
     - `revoked_at not None` → TOKEN_REVOKED
     - `Token.is_active=False` → TOKEN_INVALID
     - `Consumer.is_active=False` → TOKEN_INVALID  (consumer deshabilitado)
6. Cachea el resultado (`set_token_valid`) y devuelve el `Consumer`.

Las fechas en MySQL son *naive*; se interpretan como UTC mediante `_as_utc`.
"""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from ..cache.redis import RedisCache
from ..config import Settings
from ..db.models import Consumer, Token
from ..errors import (
    TokenExpiredError,
    TokenInvalidError,
    TokenRevokedError,
)
from ..security import hash_token


# --- helpers de tiempo ------------------------------------------------------
def _as_utc(dt: datetime | None) -> datetime | None:
    """Normaliza un datetime a aware-UTC. Los naive (de MySQL) se asumen UTC."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


# --- extracción del header --------------------------------------------------
def _extract_bearer(authorization: str | None) -> str:
    """Devuelve el token plano desde `Authorization: Bearer <token>`."""
    if not authorization:
        raise TokenInvalidError()
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise TokenInvalidError()
    return parts[1].strip()


# --- consultas BD -----------------------------------------------------------
async def _load_consumer_by_hash(
    tokens_sessionmaker: async_sessionmaker,
    token_hash: str,
) -> Consumer | None:
    """Carga sólo el Consumer asociado a un hash (path de caché positiva)."""
    async with tokens_sessionmaker() as session:
        row = await session.execute(
            select(Consumer)
            .join(Token, Token.consumer_id == Consumer.id)
            .where(Token.token_hash == token_hash)
        )
        return row.scalars().first()


async def _load_token_with_consumer(
    tokens_sessionmaker: async_sessionmaker,
    token_hash: str,
) -> tuple[Token, Consumer] | None:
    """Carga el par (Token, Consumer) por hash (path de validación completa)."""
    async with tokens_sessionmaker() as session:
        row = await session.execute(
            select(Token, Consumer)
            .join(Consumer, Token.consumer_id == Consumer.id)
            .where(Token.token_hash == token_hash)
        )
        couple = row.first()
        return couple if couple is not None else None


# --- núcleo de validación ---------------------------------------------------
async def validate_token(
    authorization: str | None,
    tokens_sessionmaker: async_sessionmaker,
    cache: RedisCache,
    settings: Settings,
) -> Consumer:
    """Valida el `Authorization` y devuelve el `Consumer` autenticado.

    Lanza TokenInvalid/Expired/Revoked (401) según corresponda. El orquestador
    (Fase C) traduce `AppError` al payload uniforme `{error:{code,message}}`.
    """
    token = _extract_bearer(authorization)
    token_hash = hash_token(token, settings.token_pepper)

    # 3. blacklist de revocados (Redis)
    if await cache.is_revoked(token_hash):
        raise TokenRevokedError()

    # 4. caché de validez (~30 s)
    cached = await cache.get_token_valid(token_hash)
    if cached is True:
        consumer = await _load_consumer_by_hash(tokens_sessionmaker, token_hash)
        if consumer is not None:
            return consumer
        # Inconsistencia caché↔BD (ej. borrado tras cachear): invalidar y
        # re-evaluar contra BD para responder con código preciso.
        await cache.invalidate_token(token_hash)
    # cached False → re-evalúa contra BD (emite código preciso).

    # 5. consulta BD + reglas
    couple = await _load_token_with_consumer(tokens_sessionmaker, token_hash)
    if couple is None:
        await cache.set_token_valid(token_hash, False)
        raise TokenInvalidError()
    token_row, consumer = couple
    now = datetime.now(timezone.utc)

    if _as_utc(token_row.expires_at) is not None and _as_utc(token_row.expires_at) < now:
        await cache.set_token_valid(token_hash, False)
        raise TokenExpiredError()
    if token_row.revoked_at is not None:
        await cache.set_token_valid(token_hash, False)
        raise TokenRevokedError()
    if not token_row.is_active:
        await cache.set_token_valid(token_hash, False)
        raise TokenInvalidError()
    if not consumer.is_active:
        # Consumer deshabilitado → su token no autentica (defensa en profundidad).
        await cache.set_token_valid(token_hash, False)
        raise TokenInvalidError()

    # 6. cachear positivo y devolver
    await cache.set_token_valid(token_hash, True)
    return consumer


# --- dependencia FastAPI ----------------------------------------------------
async def get_current_consumer(request: Request) -> Consumer:
    """Dependencia: valida el token del request y devuelve el `Consumer`.

    Lee `Authorization` y resuelve `Database.tokens_session`, `RedisCache` y
    `Settings` desde `request.app.state` (montados por el orquestador en Fase C).
    """
    settings: Settings = request.app.state.settings
    db = request.app.state.db
    cache: RedisCache = request.app.state.cache
    return await validate_token(
        request.headers.get("authorization"),
        db.tokens_session,
        cache,
        settings,
    )


__all__ = ["validate_token", "get_current_consumer"]
