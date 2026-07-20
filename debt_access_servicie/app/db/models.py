"""Modelos SQLAlchemy 2.

- `Base`: NUESTRAS tablas (Consumer, Token) en `debt_access_servicie` — Alembic.
- `ExternalBase`: tablas externas de SOLO LECTURA (aradial_services, exchange_rate_responses)
  en otras BDs. Metadato separado para que Alembic NO intente gestionarlas.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ExternalBase(DeclarativeBase):
    pass


# --- Nuestras tablas (RW) — debt_access_servicie ----------------------------
class Consumer(Base):
    __tablename__ = "consumers"

    id: Mapped[int] = mapped_column(
        # BIGINT en mysql/pg/mssql; INTEGER (alias rowid) en sqlite para que
        # autoincremente — BigInteger no autoincrementa en SQLite.
        BigInteger().with_variant(Integer(), "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    origin_type: Mapped[str] = mapped_column(
        # native_enum=False → VARCHAR(20) + CHECK (portable mysql/pg/sqlite/mssql).
        Enum("internal", "external", name="consumer_origin", native_enum=False, length=20),
        nullable=False,
        default="external",
        server_default="external",
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Token(Base):
    __tablename__ = "tokens"

    id: Mapped[int] = mapped_column(
        # BIGINT en mysql/pg/mssql; INTEGER (alias rowid) en sqlite para que
        # autoincremente — BigInteger no autoincrementa en SQLite.
        BigInteger().with_variant(Integer(), "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    consumer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("consumers.id"), index=True, nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )


# --- Tablas externas (RO) ---------------------------------------------------
class AradialService(ExternalBase):
    __tablename__ = "aradial_services"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    concept_motive_id: Mapped[int | None] = mapped_column(BigInteger, index=True)
    name: Mapped[str | None] = mapped_column(String(255))
    recurrency: Mapped[str | None] = mapped_column(String(255))
    rate: Mapped[str | None] = mapped_column(String(255))
    currency_id: Mapped[str | None] = mapped_column(String(255))


class ExchangeRateResponse(ExternalBase):
    __tablename__ = "exchange_rate_responses"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    rate: Mapped[Decimal] = mapped_column(Numeric(10, 4))
    date: Mapped[date] = mapped_column(Date, index=True)
