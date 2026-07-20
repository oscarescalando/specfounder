"""Jerarquía de errores de aplicación → payload uniforme {error:{code,message}}.

Cada AppError lleva `code` estable y `status` HTTP. `main.py` registra un handler
que devuelve `e.to_payload()` y un handler genérico que mapea a INTERNAL_ERROR.
"""
from __future__ import annotations

from typing import Any


class AppError(Exception):
    code: str = "INTERNAL_ERROR"
    status: int = 500
    message: str = "Error inesperado"

    def __init__(self, message: str | None = None, **ctx: Any):
        super().__init__(message or self.message)
        if message is not None:
            self.message = message
        self.context: dict[str, Any] = ctx

    def to_payload(self) -> dict[str, Any]:
        return {"error": {"code": self.code, "message": self.message}}


# --- Autenticación / autorización (401/403) ---------------------------------
class TokenInvalidError(AppError):
    code = "TOKEN_INVALID"
    status = 401
    message = "Token inválido"


class TokenExpiredError(AppError):
    code = "TOKEN_EXPIRED"
    status = 401
    message = "El token ha expirado"


class TokenRevokedError(AppError):
    code = "TOKEN_REVOKED"
    status = 401
    message = "El token fue revocado"


class OriginForbiddenError(AppError):
    code = "ORIGIN_FORBIDDEN"
    status = 403
    message = "Origen no autorizado"


class AdminUnauthorizedError(AppError):
    code = "ADMIN_UNAUTHORIZED"
    status = 401
    message = "Credenciales de administración inválidas"


class AdminNetworkForbiddenError(AppError):
    code = "ADMIN_NETWORK_FORBIDDEN"
    status = 403
    message = "Acceso administrativo permitido solo desde la red interna"


# --- Abuso (429) ------------------------------------------------------------
class RateLimitExceededError(AppError):
    code = "RATE_LIMIT_EXCEEDED"
    status = 429
    message = "Se ha excedido el límite de uso"


# --- Dependencias (502/503) — fail-safe ADR-0004 ----------------------------
class DebtSourceUnavailableError(AppError):
    code = "DEBT_SOURCE_UNAVAILABLE"
    status = 502
    message = "No se pudo obtener la deuda del contrato"


class RateUnavailableError(AppError):
    code = "RATE_UNAVAILABLE"
    status = 503
    message = "No se pudo obtener la tasa del día"


class FactorSourceUnavailableError(AppError):
    code = "FACTOR_SOURCE_UNAVAILABLE"
    status = 503
    message = "No se pudo resolver el factor del catálogo"


# --- Inesperado (500) -------------------------------------------------------
class UnexpectedError(AppError):
    code = "INTERNAL_ERROR"
    status = 500
    message = "Error inesperado del servicio"
