#!/usr/bin/env python3
"""Revoca (desactiva) o elimina físicamente un token por id.

- Por defecto: revocación soft (revoked_at=ahora + is_active=false), igual que
  DELETE /admin/tokens.
- Con --force: DELETE físico de la fila (irreversible).

Uso:
  python scripts/revoke_token.py 12
  python scripts/revoke_token.py 12 --force
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy.orm import Session  # noqa: E402

from app.cli_tokens import cache_blacklist, now_naive_utc, sync_engine  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db.models import Token  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Revoca (soft) o elimina (--force) un token.")
    p.add_argument("id", type=int, help="ID del token.")
    p.add_argument(
        "--force",
        action="store_true",
        help="Elimina la fila físicamente (irreversible).",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = get_settings()
    now = now_naive_utc()

    engine = sync_engine(settings)
    with Session(engine) as session:
        tok = session.get(Token, args.id)
        if tok is None:
            print(f"ERROR: token id={args.id} no encontrado.", file=sys.stderr)
            return 1
        token_hash = tok.token_hash
        if args.force:
            session.delete(tok)
            action = "eliminado físicamente"
        else:
            tok.revoked_at = now
            tok.is_active = False
            tok.updated_at = now
            action = "revocado (soft)"
        session.commit()

    # best-effort: mata el uso en vuelo del hash en caché.
    cache_blacklist(settings, token_hash)
    print(f"Token {args.id} {action}. hash={token_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
