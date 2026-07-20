"""Tests unitarios puros para `app.security` (HMAC-SHA256 + tokens).

Cobertura:
- hash_token determinista (mismo input → mismo hex 64); pepper distinto → hash distinto.
- generate_token() devuelve strings únicos y url-safe.
- constant_time_equal: igualdad y desigualdad anti-timing.

Sin BD, sin Redis, sin I/O.
"""
from __future__ import annotations

import re

from pydantic import SecretStr

from app.security import constant_time_equal, generate_token, hash_token

_HEX64 = re.compile(r"[0-9a-f]{64}")
_URLSAFE = re.compile(r"[A-Za-z0-9_-]+")


# --- hash_token -------------------------------------------------------------
def test_hash_token_determinista_mismo_input_mismo_hash():
    h1 = hash_token("abc-123", "pepper-A")
    h2 = hash_token("abc-123", "pepper-A")
    assert h1 == h2
    assert len(h1) == 64
    assert _HEX64.fullmatch(h1)


def test_hash_token_pepper_distinto_hash_distinto():
    h1 = hash_token("abc-123", "pepper-A")
    h2 = hash_token("abc-123", "pepper-B")
    assert h1 != h2


def test_hash_token_token_distinto_hash_distinto():
    h1 = hash_token("token-uno", "pepper")
    h2 = hash_token("token-dos", "pepper")
    assert h1 != h2


def test_hash_token_acepta_secretstr_como_pepper():
    """La configuración guarda el pepper como SecretStr; debe aceptarlo."""
    h_secret = hash_token("tok", SecretStr("pep"))
    h_plain = hash_token("tok", "pep")
    assert h_secret == h_plain


# --- generate_token ---------------------------------------------------------
def test_generate_token_son_unicos():
    tokens = {generate_token() for _ in range(50)}
    assert len(tokens) == 50  # colisión improbable; si falla, el generador está roto


def test_generate_token_es_url_safe():
    for _ in range(20):
        t = generate_token()
        assert _URLSAFE.fullmatch(t), f"token con caracteres no url-safe: {t!r}"
        # sin '+' ni '/' ni '=' (base64url estricto)
        assert not any(c in t for c in "+/=")


def test_generate_token_no_es_trivialmente_predecible():
    """Dos llamadas consecutivas no deben ser iguales."""
    assert generate_token() != generate_token()


# --- constant_time_equal ----------------------------------------------------
def test_constant_time_equal_iguales():
    assert constant_time_equal("a", "a") is True
    assert constant_time_equal("mismo-secreto", "mismo-secreto") is True


def test_constant_time_equal_distintos():
    assert constant_time_equal("a", "b") is False
    assert constant_time_equal("casi-secreto", "casi-secret") is False
