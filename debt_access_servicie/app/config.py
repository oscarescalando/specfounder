"""Configuración central por entorno (pydantic-settings v2). Lee `.env`."""
from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

# Motores soportados para la BD de tokens/consumers (RW). Las BD externas
# (aradial/rate) son siempre MySQL. El motor se elige por el scheme de la URL.
SUPPORTED_TOKEN_DIALECTS = frozenset({"mysql", "postgresql", "sqlite", "mssql"})


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- General ------------------------------------------------------------
    app_env: Literal["dev", "prod"] = "dev"
    round_mode: Literal["truncate", "round"] = "truncate"  # ROUND_DOWN | ROUND_HALF_UP

    # --- API externa: deuda -------------------------------------------------
    getcontractdebt_url: str = "http://172.30.89.28/api/getcontractdebt"
    getcontractdebt_method: Literal["GET", "POST"] = "POST"  # la API real exige POST
    getcontractdebt_timeout: float = 3.0
    getcontractdebt_retries: int = 2
    getcontractdebt_auth_header: str = ""  # p. ej. "Authorization"
    getcontractdebt_auth_value: str = ""   # p. ej. "Bearer xxx"

    # --- API externa: tasa --------------------------------------------------
    getexchangerate_url: str = "http://172.30.89.28/api/getexchangerate"
    getexchangerate_timeout: float = 2.0

    # --- Bases de datos MySQL (3 conexiones separadas) ---------------------
    db_aradial_url: str = "mysql+aiomysql://dev:root@127.0.0.1:3306/mivnet4"
    db_rate_url: str = "mysql+aiomysql://dev:root@127.0.0.1:3306/caja_v2"
    db_tokens_url: str = "mysql+aiomysql://dev:root@127.0.0.1:3306/debt_access_servicie"
    db_sync_tokens_url: str = "mysql+pymysql://dev:root@127.0.0.1:3306/debt_access_servicie"
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # --- Redis --------------------------------------------------------------
    redis_url: str = "redis://localhost:6379/0"
    cache_rate_ttl: int = 86_400     # tasa del día: 24 h
    cache_aradial_ttl: int = 600     # factor aradial por motive: 10 min
    token_cache_ttl: int = 30        # validación de token: 30 s
    token_blacklist_ttl: int = 86_400

    # --- Tokens de consumidor (HMAC-SHA256 + pepper) -----------------------
    token_pepper: SecretStr = SecretStr("DEV_LOCAL_PEPPER_CHANGE_ME")

    # --- Superficie admin /admin/tokens ------------------------------------
    admin_master_user: str = "admin"
    admin_master_password: SecretStr = SecretStr("admin")
    internal_cidrs: Annotated[list[str], NoDecode] = [
        "127.0.0.0/8",
        "10.0.0.0/8",
        "172.16.0.0/12",
        "192.168.0.0/16",
    ]

    # --- Rate-limit (SC-4) --------------------------------------------------
    rate_limit_per_consumer_per_min: int = 120
    rate_limit_global_per_min: int = 6000

    # --- HTTP client (hacia getcontractdebt) -------------------------------
    http_max_connections: int = 800
    http_max_keepalive: int = 200

    @field_validator("internal_cidrs", mode="before")
    @classmethod
    def _split_cidrs(cls, v):
        if isinstance(v, str):
            return [c.strip() for c in v.split(",") if c.strip()]
        return v

    @field_validator("db_tokens_url", "db_sync_tokens_url")
    @classmethod
    def _validate_tokens_dialect(cls, v: str) -> str:
        """La BD de tokens debe usar uno de los motores soportados.

        Se valida sólo el dialecto (parte antes de '+'), sin importar drivers:
        mysql | postgresql | sqlite | mssql.
        """
        if not isinstance(v, str) or "://" not in v:
            raise ValueError(f"URL de BD de tokens inválida: {v!r}")
        dialect = v.split("://", 1)[0].split("+", 1)[0].strip().lower()
        if dialect not in SUPPORTED_TOKEN_DIALECTS:
            raise ValueError(
                f"Motor de BD no soportado para tokens: {dialect!r}. "
                f"Soportados: {sorted(SUPPORTED_TOKEN_DIALECTS)}"
            )
        return v


@lru_cache
def get_settings() -> Settings:
    """Singleton de configuración (cacheado)."""
    return Settings()  # type: ignore[call-arg]
