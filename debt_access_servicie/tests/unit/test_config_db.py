"""Tests del soporte multi-motor de la BD de tokens.

1) El validador de `db_tokens_url`/`db_sync_tokens_url` acepta los 4 motores
   soportados y rechaza el resto.
2) La migración 0001 (portable) corre en SQLite vía Alembic (upgrade/downgrade),
   probando que la migración es agnóstica del motor.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import SUPPORTED_TOKEN_DIALECTS, Settings, get_settings

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _settings_with(**overrides) -> Settings:
    return Settings(**overrides)


# --- 1) validador de dialecto ------------------------------------------------
def test_dialectos_soportados_son_los_esperados():
    assert set(SUPPORTED_TOKEN_DIALECTS) == {"mysql", "postgresql", "sqlite", "mssql"}


@pytest.mark.parametrize(
    "url",
    [
        "mysql+aiomysql://dev:root@127.0.0.1:3306/debt_access_servicie",
        "mysql+pymysql://dev:root@127.0.0.1:3306/debt_access_servicie",
        "postgresql+asyncpg://dev:root@127.0.0.1:5432/debt_access_servicie",
        "postgresql+psycopg2://dev:root@127.0.0.1:5432/debt_access_servicie",
        "sqlite+aiosqlite:///./debt_access_servicie.db",
        "sqlite:///./debt_access_servicie.db",
        "sqlite:///:memory:",
        "mssql+aioodbc://dev:root@127.0.0.1:1433/debt_access_servicie?driver=ODBC+Driver+18+for+SQL+Server",
        "mssql+pyodbc://dev:root@127.0.0.1:1433/debt_access_servicie",
    ],
)
def test_acepta_motores_soportados(url):
    s_async = _settings_with(db_tokens_url=url)
    s_sync = _settings_with(db_sync_tokens_url=url)
    assert s_async.db_tokens_url == url
    assert s_sync.db_sync_tokens_url == url


@pytest.mark.parametrize(
    "url",
    [
        "oracle://user:pass@host/db",
        "mongodb://localhost:27017/db",
        "cockroachdb://localhost/db",
        "sindetresbarras",
    ],
)
def test_rechaza_motores_no_soportados(url):
    with pytest.raises(ValidationError):
        _settings_with(db_tokens_url=url)
    with pytest.raises(ValidationError):
        _settings_with(db_sync_tokens_url=url)


# --- 2) portabilidad de la migración (Alembic sobre SQLite) -------------------
def test_migracion_alembic_es_portable_a_sqlite(tmp_path, monkeypatch):
    """La migración 0001 (portable) corre en SQLite vía Alembic upgrade→downgrade."""
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import inspect

    from app.cli_tokens import sync_engine

    db_file = tmp_path / "mig.db"
    monkeypatch.setenv("DB_SYNC_TOKENS_URL", f"sqlite:///{db_file}")
    get_settings.cache_clear()
    try:
        cfg = Config(str(PROJECT_ROOT / "alembic.ini"))
        cfg.set_main_option("script_location", str(PROJECT_ROOT / "migrations"))
        command.upgrade(cfg, "head")

        insp = inspect(sync_engine(get_settings()))
        tables = set(insp.get_table_names())
        assert {"consumers", "tokens"} <= tables
        # origin_type portable: no es un tipo ENUM nativo (VARCHAR/CHECK en sqlite)
        ot = next(c for c in insp.get_columns("consumers") if c["name"] == "origin_type")
        assert ot["type"].length == 20

        command.downgrade(cfg, "base")
        insp2 = inspect(sync_engine(get_settings()))
        assert "tokens" not in insp2.get_table_names()
        assert "consumers" not in insp2.get_table_names()
    finally:
        get_settings.cache_clear()
