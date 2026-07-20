#!/usr/bin/env python3
"""Actualiza la fecha de vencimiento de un token existente (por id).

Exactly-one de: --days (relativo a ahora) | --expires-at (absoluto ISO-8601).

Uso:
  python scripts/renew_token.py 12 --days 30
  python scripts/renew_token.py 12 --expires-at 2027-01-01T00:00:00Z
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy.orm import Session  # noqa: E402

from app.cli_tokens import cache_invalidate, iso, now_naive_utc, sync_engine  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db.models import Token  # noqa: E402


def _parse_naive_utc(value: str) -> datetime:
    """ISO-8601 (admite 'Z') → datetime naive UTC. Lanza ValueError si es inválido."""
    v = value.strip()
    if v.endswith(("Z", "z")):
        v = v[:-1] + "+00:00"
    dt = datetime.fromisoformat(v)
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Actualiza el vencimiento de un token.")
    p.add_argument("id", type=int, help="ID del token.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--days", type=int, help="Vigencia desde ahora, en días.")
    g.add_argument(
        "--expires-at",
        dest="expires_at",
        help="Fecha absoluta ISO-8601 (admite 'Z'), p.ej. 2027-01-01T00:00:00Z.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = get_settings()
    now = now_naive_utc()

    if args.days is not None:
        if args.days <= 0:
            print("ERROR: --days debe ser positivo.", file=sys.stderr)
            return 2
        new_expires = now + timedelta(days=args.days)
    else:
        try:
            new_expires = _parse_naive_utc(args.expires_at)
        except ValueError:
            print(f"ERROR: --expires-at inválido: {args.expires_at!r}", file=sys.stderr)
            return 2

    engine = sync_engine(settings)
    with Session(engine) as session:
        tok = session.get(Token, args.id)
        if tok is None:
            print(f"ERROR: token id={args.id} no encontrado.", file=sys.stderr)
            return 1
        tok.expires_at = new_expires
        tok.updated_at = now
        token_hash = tok.token_hash
        session.commit()

    # best-effort: invalida la validez cacheada para re-evaluar contra BD.
    cache_invalidate(settings, token_hash)
    print(f"Token {args.id} renovado. Nueva fecha de vencimiento: {iso(new_expires)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
