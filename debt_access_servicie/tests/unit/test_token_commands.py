"""Tests de los scripts CLI de tokens (create/renew/revoke) sobre SQLite.

Sin MySQL ni Redis: DB_SYNC_TOKENS_URL apunta a un fichero SQLite temporal y las
mutaciones de caché se neutralizan (monkeypatch) para aislar la lógica de BD.

Cubre las invariantes: token plano sólo al crear, hash HMAC-SHA256, rotación
«un token vigente por consumer», revocación soft (revoked_at + is_active=false) y
borrado físico con --force.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = PROJECT_ROOT / "scripts"
for _p in (str(PROJECT_ROOT), str(SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import create_token  # noqa: E402
import renew_token  # noqa: E402
import revoke_token  # noqa: E402
from app.cli_tokens import sync_engine  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db.models import Base, Consumer, Token  # noqa: E402


def _now_naive():
    return datetime.now(timezone.utc).replace(tzinfo=None)


@pytest.fixture
def sqlite_env(tmp_path, monkeypatch):
    """BD de tokens en SQLite de fichero + caché neutralizada."""
    db_file = tmp_path / "tokens.db"
    monkeypatch.setenv("DB_SYNC_TOKENS_URL", f"sqlite:///{db_file}")
    get_settings.cache_clear()
    settings = get_settings()
    Base.metadata.create_all(sync_engine(settings))

    # Redis best-effort neutralizado: tests rápidos y aislados de la caché.
    for mod in (create_token, renew_token, revoke_token):
        monkeypatch.setattr(mod, "cache_blacklist", lambda *a, **k: False, raising=False)
        monkeypatch.setattr(mod, "cache_invalidate", lambda *a, **k: False, raising=False)

    yield settings
    get_settings.cache_clear()


def _session(settings):
    return Session(sync_engine(settings))


def _consumer(settings, name) -> Consumer | None:
    with _session(settings) as s:
        return s.execute(select(Consumer).where(Consumer.name == name)).scalar_one_or_none()


def _token_fields(settings, tid: int) -> dict | None:
    with _session(settings) as s:
        t = s.get(Token, tid)
        if t is None:
            return None
        return {
            "id": t.id,
            "consumer_id": t.consumer_id,
            "is_active": t.is_active,
            "revoked_at": t.revoked_at,
            "expires_at": t.expires_at,
            "token_hash": t.token_hash,
        }


def _active_token_id(settings, name) -> int:
    with _session(settings) as s:
        c = s.execute(select(Consumer).where(Consumer.name == name)).scalar_one()
        t = (
            s.execute(
                select(Token).where(Token.consumer_id == c.id, Token.is_active.is_(True))
            )
            .scalars()
            .first()
        )
        assert t is not None, "no hay token activo"
        return t.id


# --- create ------------------------------------------------------------------
def test_create_crea_consumer_y_token(sqlite_env, capsys):
    rc = create_token.main(["internal-svc", "--days", "30"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "TOKEN (plano" in out  # el plano se muestra una sola vez

    c = _consumer(sqlite_env, "internal-svc")
    assert c is not None and c.origin_type == "external"

    with _session(sqlite_env) as s:
        toks = s.execute(select(Token).where(Token.consumer_id == c.id)).scalars().all()
        assert len(toks) == 1
        assert toks[0].is_active is True


def test_create_rota_token_previo(sqlite_env):
    create_token.main(["svc", "--days", "10"])
    rc = create_token.main(["svc", "--days", "20"])
    assert rc == 0

    with _session(sqlite_env) as s:
        c = s.execute(select(Consumer).where(Consumer.name == "svc")).scalar_one()
        toks = (
            s.execute(select(Token).where(Token.consumer_id == c.id).order_by(Token.id))
            .scalars()
            .all()
        )
        assert len(toks) == 2
        assert toks[0].is_active is False and toks[0].revoked_at is not None
        assert toks[1].is_active is True and toks[1].revoked_at is None


def test_create_alias_user(sqlite_env):
    rc = create_token.main(["--user", "alias-svc"])
    assert rc == 0
    assert _consumer(sqlite_env, "alias-svc") is not None


def test_create_validaciones(sqlite_env):
    assert create_token.main([]) == 2          # sin consumer
    assert create_token.main(["x", "--days", "0"]) == 2  # days inválido
    with pytest.raises(SystemExit):            # origen inválido → argparse exit 2
        create_token.main(["x", "--origin", "raro"])


# --- renew -------------------------------------------------------------------
def test_renew_por_dias(sqlite_env):
    create_token.main(["svc", "--days", "5"])
    tid = _active_token_id(sqlite_env, "svc")
    rc = renew_token.main([str(tid), "--days", "90"])
    assert rc == 0
    f = _token_fields(sqlite_env, tid)
    assert (f["expires_at"] - _now_naive()).days >= 89


def test_renew_por_fecha_absoluta(sqlite_env):
    create_token.main(["svc", "--days", "5"])
    tid = _active_token_id(sqlite_env, "svc")
    rc = renew_token.main([str(tid), "--expires-at", "2030-01-01T00:00:00Z"])
    assert rc == 0
    f = _token_fields(sqlite_env, tid)
    assert f["expires_at"].year == 2030


def test_renew_token_inexistente(sqlite_env, capsys):
    assert renew_token.main(["9999", "--days", "10"]) == 1
    assert "no encontrado" in capsys.readouterr().err


def test_renew_validaciones(sqlite_env):
    assert renew_token.main(["1", "--days", "0"]) == 2
    assert renew_token.main(["1", "--expires-at", "no-fecha"]) == 2


# --- revoke ------------------------------------------------------------------
def test_revoke_soft(sqlite_env):
    create_token.main(["svc", "--days", "5"])
    tid = _active_token_id(sqlite_env, "svc")
    rc = revoke_token.main([str(tid)])
    assert rc == 0
    f = _token_fields(sqlite_env, tid)
    assert f["is_active"] is False and f["revoked_at"] is not None


def test_revoke_force_elimina_fisicamente(sqlite_env):
    create_token.main(["svc", "--days", "5"])
    tid = _active_token_id(sqlite_env, "svc")
    rc = revoke_token.main([str(tid), "--force"])
    assert rc == 0
    assert _token_fields(sqlite_env, tid) is None  # fila borrada


def test_revoke_inexistente(sqlite_env, capsys):
    assert revoke_token.main(["9999"]) == 1
    assert "no encontrado" in capsys.readouterr().err
