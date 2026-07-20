#!/usr/bin/env python3
"""Crea un token para un consumer (cuenta de servicio).

Invariante «un token vigente por consumer»: al crear se revocan los tokens
activos previos del consumer (rotación), igual que POST /admin/tokens.

El token PLANO se imprime UNA sola vez: guárdalo, no se persiste ni se recupera.

Uso:
  python scripts/create_token.py internal-svc
  python scripts/create_token.py internal-svc --origin internal --days 30
  python scripts/create_token.py --user internal-svc --days 365
"""
from __future__ import annotations

import argparse
import sys
from datetime import timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.cli_tokens import cache_blacklist, iso, now_naive_utc, sync_engine  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db.models import Consumer, Token  # noqa: E402
from app.security import generate_token, hash_token  # noqa: E402

_VALID_ORIGINS = ("internal", "external")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Crea un token para un consumer (rotando el vigente previo).",
    )
    p.add_argument("consumer", nargs="?", help="Nombre del consumer (cuenta de servicio).")
    p.add_argument("--user", dest="user", help="Alias de `consumer`.")
    p.add_argument(
        "--origin",
        default="external",
        choices=_VALID_ORIGINS,
        help="Tipo de origen del consumer (default: external).",
    )
    p.add_argument("--days", type=int, default=365, help="Vigencia en días (default: 365).")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    consumer_name = (args.consumer or args.user or "").strip()
    if not consumer_name:
        print("ERROR: indica el consumer (posicional o --user).", file=sys.stderr)
        return 2
    if args.days <= 0:
        print("ERROR: --days debe ser positivo.", file=sys.stderr)
        return 2

    settings = get_settings()
    plain = generate_token()
    token_hash = hash_token(plain, settings.token_pepper)
    now = now_naive_utc()
    expires_at = now + timedelta(days=args.days)

    revoked_hashes: list[str] = []
    engine = sync_engine(settings)
    with Session(engine) as session:
        # 1. consumer existente (por name único) o nuevo.
        consumer = session.execute(
            select(Consumer).where(Consumer.name == consumer_name)
        ).scalar_one_or_none()
        if consumer is None:
            consumer = Consumer(name=consumer_name, origin_type=args.origin, is_active=True)
            session.add(consumer)
            session.flush()

        # 2. rotación: revoca tokens activos previos (un token vigente/consumer).
        prev = session.execute(
            select(Token).where(
                Token.consumer_id == consumer.id,
                Token.is_active.is_(True),
                Token.revoked_at.is_(None),
            )
        ).scalars().all()
        for t in prev:
            t.revoked_at = now
            t.is_active = False
            t.updated_at = now
            revoked_hashes.append(t.token_hash)

        # 3. emite el nuevo token.
        new_token = Token(
            consumer_id=consumer.id,
            token_hash=token_hash,
            expires_at=expires_at,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        session.add(new_token)
        session.flush()
        out_id = new_token.id
        session.commit()

    # 4. tras commit: blacklist best-effort de los hashes revocados.
    for h in revoked_hashes:
        cache_blacklist(settings, h)

    print("=== Token creado ===")
    print(f"consumer:    {consumer_name}")
    print(f"token id:    {out_id}")
    print(f"origin:      {args.origin}")
    print(f"expires_at:  {iso(expires_at)}")
    print(f"rotados:     {len(revoked_hashes)} token(s) previo(s) revocado(s)")
    print("\nTOKEN (plano, guárdalo — no se vuelve a mostrar):")
    print(plain)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
