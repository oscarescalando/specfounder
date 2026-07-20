"""3 engines async (separados) + session makers por engine.

La BD de tokens es AGNÓSTICA del motor (mysql | postgresql | sqlite | mssql): el
motor se elige por el scheme de `db_tokens_url`. SQLite no admite las opciones de
QueuePool, así que `_engine` es consciente del dialecto; para SQLite in-memory se
usa StaticPool (comparte la única conexión entre sesiones/threads).

Redis absorbe la presión de BD; los pools son pequeños. pool_pre_ping reconecta
conexiones idle cortadas por MySQL.
"""
from __future__ import annotations

from sqlalchemy.pool import StaticPool
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    async_sessionmaker,
    create_async_engine,
)

from ..config import Settings


def _dialect_of(url: str) -> str:
    """Dialecto de una URL SQLAlchemy (parte antes de '+'). p.ej. 'sqlite'."""
    return url.split("://", 1)[0].split("+", 1)[0].strip().lower()


def _engine(url: str, settings: Settings) -> AsyncEngine:
    dialect = _dialect_of(url)
    if dialect == "sqlite":
        # SQLite ignora QueuePool/pool_size; in-memory necesita StaticPool para
        # compartir la BD entre conexiones (tests en memoria y dev).
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url:
            kwargs["poolclass"] = StaticPool
        return create_async_engine(url, **kwargs)
    # mysql / postgresql / mssql → QueuePool con los parámetros de settings.
    return create_async_engine(
        url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=5,
        pool_recycle=1800,
        pool_pre_ping=True,
    )


class Database:
    """Contiene los 3 engines y sus session makers."""

    def __init__(self, settings: Settings):
        self.aradial: AsyncEngine = _engine(settings.db_aradial_url, settings)
        self.rate: AsyncEngine = _engine(settings.db_rate_url, settings)
        self.tokens: AsyncEngine = _engine(settings.db_tokens_url, settings)
        self.aradial_session = async_sessionmaker(self.aradial, expire_on_commit=False)
        self.rate_session = async_sessionmaker(self.rate, expire_on_commit=False)
        self.tokens_session = async_sessionmaker(self.tokens, expire_on_commit=False)

    async def dispose(self) -> None:
        for engine in (self.aradial, self.rate, self.tokens):
            await engine.dispose()
