"""Superficie de administración `/admin/tokens` (ADR-0002).

CRUD de consumers/tokens para operadores internos. Cada endpoint está protegido
por la dependencia `admin_guard` (credencial maestra Basic + red interna CIDR);
el consumidor externo NUNCA llega aquí.

Invariante «un token vigente por consumidor»: al crear (POST) se revocan los
tokens activos previos del consumer (rotación) antes de emitir uno nuevo.

Errores de dominio adicionales (404/400) se definen aquí mismo porque la espina
`errors.py` sólo cubre 401/403/429/502/503/500.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from ..auth.admin_guard import admin_guard
from ..cache.redis import RedisCache
from ..db.models import Consumer, Token
from ..domain.schemas import TokenCreate, TokenCreated, TokenPatch, TokenView
from ..errors import AppError
from ..security import generate_token, hash_token

_VALID_ORIGINS = {"internal", "external"}

router = APIRouter(prefix="/admin/tokens", tags=["admin"], dependencies=[Depends(admin_guard)])


# --- errores locales (404/400) ---------------------------------------------
class TokenNotFoundError(AppError):
    code = "TOKEN_NOT_FOUND"
    status = 404
    message = "Token no encontrado"


class InvalidInputError(AppError):
    code = "INVALID_INPUT"
    status = 400
    message = "Parámetro de entrada inválido"


# --- helpers de tiempo (BD naive → UTC) ------------------------------------
def _now_naive_utc() -> datetime:
    """UTC sin tzinfo, para escribir en columnas MySQL DateTime (naive)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _iso(dt: datetime | None) -> str | None:
    """ISO-8601 en UTC con sufijo 'Z'. None permanece None."""
    if dt is None:
        return None
    aware = dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    return aware.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_naive_utc(value: str) -> datetime:
    """Parsea un string de fecha (ISO-8601, admite 'Z') → datetime naive UTC."""
    try:
        v = value.strip()
        if v.endswith("Z"):
            v = v[:-1] + "+00:00"
        dt = datetime.fromisoformat(v)
    except ValueError as exc:
        raise InvalidInputError(f"expires_at inválido: {value!r}") from exc
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _view(tok: Token, consumer: Consumer) -> TokenView:
    return TokenView(
        id=tok.id,
        consumer_id=tok.consumer_id,
        consumer_name=consumer.name,
        token_hash=tok.token_hash,
        is_active=tok.is_active,
        expires_at=_iso(tok.expires_at),  # type: ignore[arg-type]
        revoked_at=_iso(tok.revoked_at),
        created_at=_iso(tok.created_at),  # type: ignore[arg-type]
    )


# --- POST: crea consumer (si no existe) + token -----------------------------
@router.post("", response_model=TokenCreated, status_code=201)
async def create_token(body: TokenCreate, request: Request) -> TokenCreated:
    if body.origin_type not in _VALID_ORIGINS:
        raise InvalidInputError(
            f"origin_type debe ser uno de {sorted(_VALID_ORIGINS)}"
        )
    if body.expires_in_days <= 0:
        raise InvalidInputError("expires_in_days debe ser positivo")

    settings = request.app.state.settings
    db = request.app.state.db
    cache: RedisCache = request.app.state.cache
    tokens_session: async_sessionmaker = db.tokens_session

    plain_token = generate_token()
    token_hash = hash_token(plain_token, settings.token_pepper)
    now = _now_naive_utc()
    expires_at = now + timedelta(days=body.expires_in_days)

    revoked_hashes: list[str] = []
    # datos capturadas antes de cerrar la sesión para construir la respuesta
    out_id: int
    out_consumer_id: int
    out_created_at: datetime

    async with tokens_session.begin() as session:
        # 1. consumer existente o nuevo
        existing_consumer = await session.execute(
            select(Consumer).where(Consumer.name == body.consumer_name)
        )
        consumer = existing_consumer.scalars().first()
        if consumer is None:
            consumer = Consumer(
                name=body.consumer_name,
                origin_type=body.origin_type,
                is_active=True,
            )
            session.add(consumer)
            await session.flush()  # necesita consumer.id

        # 2. rotación: revoca tokens activos previos (un token vigente/consumer)
        prev_tokens = await session.execute(
            select(Token).where(
                Token.consumer_id == consumer.id,
                Token.is_active.is_(True),
                Token.revoked_at.is_(None),
            )
        )
        for tok in prev_tokens.scalars():
            tok.revoked_at = now
            tok.is_active = False
            tok.updated_at = now
            revoked_hashes.append(tok.token_hash)

        # 3. emite el nuevo token
        new_token = Token(
            consumer_id=consumer.id,
            token_hash=token_hash,
            expires_at=expires_at,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        session.add(new_token)
        await session.flush()
        out_id = new_token.id
        out_consumer_id = consumer.id
        out_created_at = new_token.created_at  # type: ignore[assignment]

    # 4. tras commit, invalida caché de los tokens revocados (evita
    #    inconsistencia caché↔BD si la transacción hubiera rolado atrás).
    for h in revoked_hashes:
        await cache.revoke(h)

    return TokenCreated(
        id=out_id,
        consumer_id=out_consumer_id,
        consumer_name=body.consumer_name,
        token=plain_token,  # plano: SOLO se devuelve aquí
        expires_at=_iso(expires_at),  # type: ignore[arg-type]
        created_at=_iso(out_created_at),  # type: ignore[arg-type]
    )


# --- GET: lista tokens (sin token plano) -----------------------------------
@router.get("", response_model=list[TokenView])
async def list_tokens(request: Request) -> list[TokenView]:
    db = request.app.state.db
    tokens_session: async_sessionmaker = db.tokens_session

    out: list[TokenView] = []
    async with tokens_session() as session:
        rows = await session.execute(
            select(Token, Consumer)
            .join(Consumer, Token.consumer_id == Consumer.id)
            .order_by(Token.id.desc())
        )
        for tok, consumer in rows.all():
            out.append(_view(tok, consumer))
    return out


# --- DELETE: revoca un token -----------------------------------------------
@router.delete("/{token_id}", response_model=TokenView)
async def revoke_token(token_id: int, request: Request) -> TokenView:
    db = request.app.state.db
    cache: RedisCache = request.app.state.cache
    tokens_session: async_sessionmaker = db.tokens_session
    now = _now_naive_utc()

    captured: tuple[int, int, str, Token] | None = None
    consumer_name = ""

    async with tokens_session.begin() as session:
        tok = await session.get(Token, token_id)
        if tok is None:
            raise TokenNotFoundError()
        tok.revoked_at = now
        tok.is_active = False
        tok.updated_at = now

        consumer_row = await session.execute(
            select(Consumer).where(Consumer.id == tok.consumer_id)
        )
        consumer = consumer_row.scalars().first()
        consumer_name = consumer.name if consumer is not None else ""
        captured = (tok.id, tok.consumer_id, tok.token_hash, tok)

    assert captured is not None  # bucle garantizado: el token existe aquí
    _, _, token_hash, tok_obj = captured
    # Revoca en caché (también invalida la validez cacheada).
    await cache.revoke(token_hash)

    # Reconstruye la vista con el consumer hallado (tok_obj detached pero con
    # expire_on_commit=False → atributos accesibles).
    return _view(
        tok_obj,
        Consumer(id=tok_obj.consumer_id, name=consumer_name, is_active=True),
    )


# --- PATCH: actualiza expires_at / is_active -------------------------------
@router.patch("/{token_id}", response_model=TokenView)
async def patch_token(
    token_id: int, body: TokenPatch, request: Request
) -> TokenView:
    db = request.app.state.db
    cache: RedisCache = request.app.state.cache
    tokens_session: async_sessionmaker = db.tokens_session

    if body.expires_at is None and body.is_active is None:
        raise InvalidInputError("Debe indicar expires_at y/o is_active")

    new_expires = _parse_naive_utc(body.expires_at) if body.expires_at else None
    token_hash: str | None = None
    tok_obj: Token | None = None
    consumer_name = ""

    async with tokens_session.begin() as session:
        tok = await session.get(Token, token_id)
        if tok is None:
            raise TokenNotFoundError()

        if new_expires is not None:
            tok.expires_at = new_expires
        if body.is_active is not None:
            tok.is_active = body.is_active
        tok.updated_at = _now_naive_utc()

        consumer_row = await session.execute(
            select(Consumer).where(Consumer.id == tok.consumer_id)
        )
        consumer = consumer_row.scalars().first()
        consumer_name = consumer.name if consumer is not None else ""

        token_hash = tok.token_hash
        tok_obj = tok

    assert tok_obj is not None and token_hash is not None
    # Invalidar la validez cacheada para que el próximo GET /debt re-evalúe
    # contra BD con los nuevos expires_at / is_active.
    await cache.invalidate_token(token_hash)

    return _view(
        tok_obj,
        Consumer(id=tok_obj.consumer_id, name=consumer_name, is_active=True),
    )


__all__ = ["router", "TokenNotFoundError", "InvalidInputError"]
