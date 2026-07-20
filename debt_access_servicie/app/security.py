"""Utilidades de seguridad puras (stdlib). Compartidas por auth, admin y seed."""
from __future__ import annotations

import hashlib
import hmac
import secrets

from pydantic import SecretStr


def hash_token(token: str, pepper: str | SecretStr) -> str:
    """HMAC-SHA256(token, pepper) → hex 64. Determinista: permite lookup O(1)."""
    p = pepper.get_secret_value() if isinstance(pepper, SecretStr) else pepper
    return hmac.new(p.encode("utf-8"), token.encode("utf-8"), hashlib.sha256).hexdigest()


def generate_token() -> str:
    """Token plano de un solo uso (se devuelve sólo al crear). ~43 chars urlsafe."""
    return secrets.token_urlsafe(32)


def constant_time_equal(a: str, b: str) -> bool:
    """Comparación anti-timing (para la credencial maestra)."""
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
