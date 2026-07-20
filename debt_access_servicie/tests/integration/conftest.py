"""Fixtures de integración: requieren MySQL + Redis + API externa REALES.

Si alguna dependencia no es alcanzable, los tests se saltan (no fallan), así la
suite es portable a entornos sin las fuentes (CI ajeno).
"""
from __future__ import annotations

import socket
import sys
from pathlib import Path

import pytest

# raíz del proyecto en sys.path para `import app`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def _reachable(host: str, port: int, timeout: float = 2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def live_deps():
    """Verifica que MySQL, Redis y la API externa estén alcanzables; si no, skip."""
    ok = (
        _reachable("127.0.0.1", 3306)
        and _reachable("127.0.0.1", 6379)
        and _reachable("172.30.89.28", 80)
    )
    if not ok:
        pytest.skip("Dependencias reales (MySQL/Redis/API 172.30.89.28) no alcanzables")
    from app.config import get_settings

    return get_settings()


@pytest.fixture(scope="session")
def client(live_deps):
    """Levanta la app in-process (ejecuta lifespan → pools reales) con TestClient."""
    from app.main import app
    from starlette.testclient import TestClient

    with TestClient(app) as c:
        yield c
