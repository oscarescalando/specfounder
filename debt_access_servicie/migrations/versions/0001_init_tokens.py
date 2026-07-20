"""init consumers + tokens

Crea las 2 tablas gestionadas (RW) de debt_access_servicie, reflejando
app.db.models.{Consumer,Token}. El resto de tablas (aradial_services,
exchange_rate_responses) son EXTERNAS de sólo lectura y NO se gestionan aquí.

Esquema AGNÓSTICO del motor (mysql | postgresql | sqlite | mssql):
- origin_type → VARCHAR(20) + CHECK (native_enum=False), portable en los 4.
- is_active → sin server_default boleano (no existe literal boleano válido en
  mysql/pg/sqlite/mssql a la vez); el ORM aporta default=True y el código lo
  setea siempre de forma explícita.
- created_at/updated_at → CURRENT_TIMESTAMP vía func.now(); además el ORM
  actualiza updated_at con onupdate=func.now() en cada UPDATE.

Revision ID: 0001
Revises:
Create Date: 2026-07-10
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- consumers -----------------------------------------------------------
    op.create_table(
        "consumers",
        sa.Column(
            "id",
            # BIGINT en mysql/pg/mssql; INTEGER (alias rowid) en sqlite para que
            # autoincremente — BigInteger no autoincrementa en SQLite.
            sa.BigInteger().with_variant(sa.Integer(), "sqlite"),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "origin_type",
            # native_enum=False → VARCHAR(20) + CHECK (portable en los 4 motores).
            sa.Enum(
                "internal",
                "external",
                name="consumer_origin",
                native_enum=False,
                length=20,
            ),
            nullable=False,
            server_default="external",
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # --- tokens --------------------------------------------------------------
    op.create_table(
        "tokens",
        sa.Column(
            "id",
            # BIGINT en mysql/pg/mssql; INTEGER (alias rowid) en sqlite para que
            # autoincremente — BigInteger no autoincrementa en SQLite.
            sa.BigInteger().with_variant(sa.Integer(), "sqlite"),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column("consumer_id", sa.BigInteger(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("revoked_at", sa.DateTime(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["consumer_id"], ["consumers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_tokens_consumer_id", "tokens", ["consumer_id"])


def downgrade() -> None:
    # drop_table se encarga de índices y FK asociadas.
    op.drop_table("tokens")
    op.drop_table("consumers")
