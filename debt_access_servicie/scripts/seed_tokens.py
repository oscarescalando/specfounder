#!/usr/bin/env python3
"""Seed de DESARROLLO: consumers + tokens con valores planos CONOCIDOS.

Tokens deterministas para tests (hash = HMAC-SHA256(plano, pepper)):

    internal-svc  (internal)  dev-token-valid-0001     -> vigente (+365d)
    expired-svc   (external)  dev-token-expired-0002   -> expirado (-1d)
    revoked-svc   (external)  dev-token-revoked-0003   -> revocado + blacklist Redis

Idempotente: corre varias veces sin duplicar (upsert por name y por token_hash).

Uso:  .venv/bin/python scripts/seed_tokens.py
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import redis  # noqa: E402
from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db.models import Consumer, Token  # noqa: E402
from app.security import hash_token  # noqa: E402

# (consumer_name, origin_type, plain_token, is_active, expires_at_delta_days, revoked)
PLANS: list[tuple[str, str, str, bool, int, bool]] = [
    ("internal-svc", "internal", "dev-token-valid-0001", True, 365, False),
    ("expired-svc", "external", "dev-token-expired-0002", True, -1, False),
    ("revoked-svc", "external", "dev-token-revoked-0003", False, 365, True),
]


def _state(is_revoked: bool, expires_at: datetime, now: datetime) -> str:
    if is_revoked:
        return "REVOKED"
    return "EXPIRED" if expires_at < now else "VALID"


def main() -> int:
    settings = get_settings()
    engine = create_engine(settings.db_sync_tokens_url, pool_pre_ping=True, future=True)
    now = datetime.now(timezone.utc).replace(tzinfo=None)  # naive UTC para MySQL DATETIME

    summary: list[tuple[str, str, str, str]] = []  # (name, plain, estado, accion)

    with Session(engine) as session:
        for name, origin, plain, is_active, exp_days, revoked in PLANS:
            token_hash = hash_token(plain, settings.token_pepper)
            expires_at = now + timedelta(days=exp_days)
            revoked_at = now if revoked else None

            # --- Consumer: upsert por nombre ---
            consumer = session.execute(
                select(Consumer).where(Consumer.name == name)
            ).scalar_one_or_none()
            if consumer is None:
                consumer = Consumer(name=name, origin_type=origin, is_active=True)
                session.add(consumer)
                session.flush()
                c_action = "creado"
            else:
                consumer.origin_type = origin
                c_action = "existía"

            # --- Token: upsert por token_hash ---
            token = session.execute(
                select(Token).where(Token.token_hash == token_hash)
            ).scalar_one_or_none()
            if token is None:
                token = Token(
                    consumer_id=consumer.id,
                    token_hash=token_hash,
                    expires_at=expires_at,
                    revoked_at=revoked_at,
                    is_active=is_active,
                )
                session.add(token)
                t_action = "creado"
            else:
                token.consumer_id = consumer.id
                token.expires_at = expires_at
                token.revoked_at = revoked_at
                token.is_active = is_active
                t_action = "actualizado"
            session.flush()

            estado = _state(revoked, expires_at, now)
            summary.append((name, plain, estado, t_action))

        session.commit()

    # --- Blacklist Redis del token revocado (opcional, best-effort) ---------
    blacklist_written = 0
    try:
        r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        r.ping()
        for name, plain, estado, _ in summary:
            if estado == "REVOKED":
                h = hash_token(plain, settings.token_pepper)
                r.set(f"revoked:{h}", "1", ex=settings.token_blacklist_ttl)
                blacklist_written += 1
    except Exception as e:  # noqa: BLE001
        print(f"[WARN] Blacklist Redis omitida: {e}")

    # --- Resumen legible -----------------------------------------------------
    print("\n=== Seed completado ===")
    print(f"Consumers/tokens procesados: {len(summary)}")
    print(f"{'CONSUMER':<14} {'TOKEN PLANO':<26} {'ESTADO':<9} ACCIÓN")
    print("-" * 64)
    for name, plain, estado, accion in summary:
        print(f"{name:<14} {plain:<26} {estado:<9} {accion}")
    if blacklist_written:
        print(f"\nBlacklist Redis: {blacklist_written} hash(s) "
              f"(clave 'revoked:<hash>', TTL {settings.token_blacklist_ttl}s)")
    print("\nTokens planos listos para tests:")
    for _, plain, _, _ in summary:
        print(f"  {plain}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
