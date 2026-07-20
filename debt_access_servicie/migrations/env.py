"""Configuración Alembic para debt_access_servicie.

- Usa el driver SÍNCRONO (pymysql) con `settings.db_sync_tokens_url` aunque la
  app en runtime sea async (aiomysql): Alembic sólo hace DDL síncrono.
- Importa `app.db.models` para que `Base.metadata` registre `Consumer`/`Token`.
"""
from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# --- Hacer importable el paquete `app` --------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import get_settings  # noqa: E402
from app.db.models import Base  # noqa: E402  (registra Consumer/Token en Base.metadata)

# --- Config Alembic ---------------------------------------------------------
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Inyecta la URL síncrona desde la configuración de la app (no en alembic.ini).
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.db_sync_tokens_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Genera SQL sin conectar a la BD (--sql)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Ejecuta las migraciones contra la BD conectada."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
