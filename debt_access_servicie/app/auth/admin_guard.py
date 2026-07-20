"""Guardia de administración (ADR-0002): credencial maestra Basic + sólo red
interna (CIDR). El consumidor externo NUNCA accede a `/admin`.

Doble barrera:
1. `is_internal_ip(client_host, internal_cidrs)` → si False, 403
   `ADMIN_NETWORK_FORBIDDEN` (sin revelar nada sobre credenciales).
2. `Authorization: Basic base64(user:pass)` decodificado y comparado con
   `admin_master_user` / `admin_master_password` usando `constant_time_equal`
   (anti-timing). Cualquier desfase → 401 `ADMIN_UNAUTHORIZED`.
"""
from __future__ import annotations

import base64
import binascii
import ipaddress

from fastapi import Request

from ..config import Settings
from ..errors import AdminNetworkForbiddenError, AdminUnauthorizedError
from ..security import constant_time_equal


def is_internal_ip(host: str, cidrs: list[str]) -> bool:
    """True si `host` pertenece a alguna de las redes CIDR permitidas.

    - `host` inválido/desconocido → False (fail-closed).
    - CIDRs inválidos en configuración se ignoran (no rompen la comparación).
    """
    if not host:
        return False
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    for cidr in cidrs:
        try:
            if ip in ipaddress.ip_network(cidr, strict=False):
                return True
        except ValueError:
            continue
    return False


def _decode_basic(authorization: str | None) -> tuple[str, str] | None:
    """Decodifica `Authorization: Basic ...` → (user, password) o None."""
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "basic":
        return None
    try:
        raw = base64.b64decode(parts[1].strip(), validate=True)
        decoded = raw.decode("utf-8")
    except (ValueError, binascii.Error, UnicodeDecodeError):
        return None
    # Divide sólo por la primera ':' (la password puede contener ':').
    if ":" not in decoded:
        return None
    user, _, password = decoded.partition(":")
    return user, password


async def require_admin(
    authorization: str | None, client_host: str, settings: Settings
) -> None:
    """Lanza AdminNetworkForbidden (403) o AdminUnauthorized (401) si falla."""
    # 1. restricción de red (se chequea primero: fail-closed sobre la red).
    if not is_internal_ip(client_host, settings.internal_cidrs):
        raise AdminNetworkForbiddenError()

    # 2. credencial maestra Basic.
    creds = _decode_basic(authorization)
    if creds is None:
        raise AdminUnauthorizedError()
    user, password = creds

    # Compara AMBOS en tiempo constante ANTES de decidir (evita corto-circuito
    # que filtraría qué componente falló vía timing).
    expected_pass = settings.admin_master_password.get_secret_value()
    user_ok = constant_time_equal(user, settings.admin_master_user)
    pass_ok = constant_time_equal(password, expected_pass)
    if not (user_ok and pass_ok):
        raise AdminUnauthorizedError()


async def admin_guard(request: Request) -> None:
    """Dependencia FastAPI para todos los endpoints `/admin/tokens`.

    NOTA: es `async` porque delega en `require_admin` (declarada async en el
    SPEC). `request.client` puede ser None en escenarios sin conexión real
    (p. ej. algunos tests) → host="" → fail-closed a 403.
    """
    settings: Settings = request.app.state.settings
    client_host = request.client.host if request.client else ""
    await require_admin(
        request.headers.get("authorization"),
        client_host,
        settings,
    )


__all__ = ["is_internal_ip", "require_admin", "admin_guard"]
