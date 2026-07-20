"""Cliente HTTP compartido y reintento con backoff exponencial (ADR-0004).

- `build_http_client`: construye un `httpx.AsyncClient` con límites de conexión
  (max_connections / max_keepalive) tomados de la configuración. El timeout por
  defecto del cliente es el de `getcontractdebt`; cada llamador pasa su propio
  timeout por petición, así el cliente único sirve a ambas fuentes externas.
- `request_with_retry`: 2 reintentos (configurables) SÓLO para transitorios
  (`httpx.TimeoutException`, `httpx.TransportError`) y respuestas 5xx, con
  backoff exponencial. Los 4xx se devuelven sin reintento (fallos definitivos).
  Tras agotar reintentos por 5xx se DEVUELVE la última respuesta (decide el
  llamador); por excepción transitoria se RELANZA la excepción.
"""
from __future__ import annotations

import asyncio
import time

import httpx

from ..config import Settings
from ..logging_setup import get_logger

# Backoff base (s). Intento 1 falla -> espera 0.1s; intento 2 falla -> 0.2s.
_BACKOFF_BASE = 0.1


def build_http_client(settings: Settings) -> httpx.AsyncClient:
    """Construye el `AsyncClient` compartido hacia las APIs externas.

    Limits: max_connections y max_keepalive_connections desde Settings.
    Timeout por defecto del cliente = `getcontractdebt_timeout` (los llamadores
    sobreescriben por petición con su timeout específico).
    """
    limits = httpx.Limits(
        max_connections=settings.http_max_connections,
        max_keepalive_connections=settings.http_max_keepalive,
    )
    timeout = httpx.Timeout(settings.getcontractdebt_timeout)
    return httpx.AsyncClient(limits=limits, timeout=timeout)


async def _backoff(attempt: int) -> None:
    """Espera exponencial: base * 2^(attempt-1). attempt empieza en 1."""
    delay = _BACKOFF_BASE * (2 ** (attempt - 1))
    await asyncio.sleep(delay)


async def request_with_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    *,
    json: dict | None = None,
    headers: dict[str, str] | None = None,
    timeout: float | httpx.Timeout | None = None,
    retries: int = 2,
) -> httpx.Response:
    """Ejecuta una petición HTTP reintentando SÓLO fallos transitorios.

    Transitorios (reintentan): `httpx.TimeoutException`, `httpx.TransportError`
    y respuestas con status >= 500. Los 4xx se devuelven tal cual (no reintento).

    Comportamiento al agotar reintentos:
      - Si el último intento produjo 5xx → se DEVUELVE esa respuesta (el llamador
        decide cómo tratarla, p. ej. mapear a 502).
      - Si el último intento lanzó Timeout/TransportError → se RELANZA la
        excepción (el llamador la envuelve en el error de aplicación que toque).
    """
    log = get_logger("clients.http")
    max_attempts = 1 + max(0, retries)

    for attempt in range(1, max_attempts + 1):
        t0 = time.monotonic()
        try:
            resp = await client.request(
                method, url, json=json, headers=headers, timeout=timeout
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            latency_ms = int((time.monotonic() - t0) * 1000)
            if attempt <= retries:
                log.warning(
                    "error transitorio, reintentando",
                    method=method,
                    url=url,
                    attempt=attempt,
                    error=type(exc).__name__,
                    latency_ms=latency_ms,
                )
                await _backoff(attempt)
                continue
            log.error(
                "error transitorio definitivo",
                method=method,
                url=url,
                attempt=attempt,
                error=type(exc).__name__,
            )
            raise

        latency_ms = int((time.monotonic() - t0) * 1000)

        # 5xx transitorio → reintentar (salvo en el último intento).
        if resp.status_code >= 500 and attempt <= retries:
            log.warning(
                "respuesta 5xx transitoria, reintentando",
                method=method,
                url=url,
                status=resp.status_code,
                attempt=attempt,
                latency_ms=latency_ms,
            )
            await _backoff(attempt)
            continue

        log.info(
            "respuesta http",
            method=method,
            url=url,
            status=resp.status_code,
            attempt=attempt,
            latency_ms=latency_ms,
        )
        return resp

    # Inalcanzable: el bucle siempre retorna o relanza en su última iteración
    # (cuando attempt > retries no se hace `continue` y se devuelve la respuesta).
    raise AssertionError("request_with_retry: estado inalcanzable")
