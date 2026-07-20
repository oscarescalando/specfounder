"""Cliente de la fuente externa `getcontractdebt` (ADR-0003: SIN caché).

POST `getcontractdebt_url` con body `{"contract_id": N}`. Cabeceras Accept y
Content-Type JSON, más auth opcional (auth_header/auth_value de Settings).

Resiliencia (ADR-0004, fail-safe):
  - Reintentos transitorios delegados en `request_with_retry` (2, backoff).
  - Tras agotar reintentos: 5xx/timeout/conn → `DebtSourceUnavailableError` (502).
  - 4xx (no reintento) → también 502 (la API real siempre responde 200; un 4xx
    es una anomalía de la fuente que el servicio trata como indisponible).

Parsing (realidad verificada de la fuente):
  - 200 array de `payment_note` → `ContractDebtResult(tiene_deuda=True, notes)`.
  - 200 objeto `{message:"Debt Not Exist",status:"failure"}` →
    `ContractDebtResult(tiene_deuda=False, notes=[])`.
  - `amount` (nota y concepto) se parsea con `to_decimal` (nunca float).
"""
from __future__ import annotations

import time

import httpx

from ..config import Settings
from ..constants import DEBT_NOT_EXIST_MSG
from ..decimals import to_decimal
from ..errors import DebtSourceUnavailableError
from ..logging_setup import get_logger
from .contracts import ContractDebtResult, RawConcept, RawNote
from .http import request_with_retry


class ContractDebtClient:
    """Lee la deuda de un contrato desde la API `getcontractdebt`. Sin caché."""

    def __init__(self, http: httpx.AsyncClient, settings: Settings):
        self._http = http
        self._s = settings
        self._log = get_logger("clients.contractdebt")

    async def get(self, contract_id: int) -> ContractDebtResult:
        headers: dict[str, str] = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if self._s.getcontractdebt_auth_header and self._s.getcontractdebt_auth_value:
            headers[self._s.getcontractdebt_auth_header] = self._s.getcontractdebt_auth_value

        url = self._s.getcontractdebt_url
        method = self._s.getcontractdebt_method
        t0 = time.monotonic()

        try:
            resp = await request_with_retry(
                self._http,
                method,
                url,
                json={"contract_id": contract_id},
                headers=headers,
                timeout=self._s.getcontractdebt_timeout,
                retries=self._s.getcontractdebt_retries,
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            latency_ms = int((time.monotonic() - t0) * 1000)
            self._log.error(
                "fuente de deuda indisponible",
                contract_id=contract_id,
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            raise DebtSourceUnavailableError(
                "No se pudo contactar con la fuente de deuda",
                contract_id=contract_id,
            )

        latency_ms = int((time.monotonic() - t0) * 1000)

        # Cualquier no-2xx tras reintentos → indisponible (fail-safe 502).
        if resp.status_code >= 400:
            self._log.error(
                "fuente de deuda respondió con error HTTP",
                contract_id=contract_id,
                status=resp.status_code,
                latency_ms=latency_ms,
            )
            raise DebtSourceUnavailableError(
                "La fuente de deuda respondió con error",
                contract_id=contract_id,
                status=resp.status_code,
            )

        try:
            payload = resp.json()
        except ValueError as exc:
            self._log.error(
                "respuesta de deuda no es JSON válido",
                contract_id=contract_id,
                error=type(exc).__name__,
                latency_ms=latency_ms,
            )
            raise DebtSourceUnavailableError(
                "Respuesta de deuda malformada",
                contract_id=contract_id,
            )

        result = self._parse(payload, contract_id)
        self._log.info(
            "deuda obtenida",
            contract_id=contract_id,
            tiene_deuda=result.tiene_deuda,
            notas=len(result.notes),
            status=resp.status_code,
            latency_ms=latency_ms,
        )
        return result

    # --- Parsing ----------------------------------------------------------
    def _parse(self, payload, contract_id: int) -> ContractDebtResult:
        # 200 array de notas → tiene deuda.
        if isinstance(payload, list):
            notes = [self._parse_note(n) for n in payload if isinstance(n, dict)]
            return ContractDebtResult(tiene_deuda=True, notes=notes)

        # 200 objeto: mensaje "Debt Not Exist" o status "failure" → sin deuda.
        if isinstance(payload, dict):
            msg = str(payload.get("message") or "").strip()
            status = str(payload.get("status") or "").strip()
            if msg == DEBT_NOT_EXIST_MSG or status == "failure":
                return ContractDebtResult(tiene_deuda=False, notes=[])

        # Forma inesperada: fail-safe sin deuda + advertencia (no romper al usuario).
        self._log.warning(
            "respuesta 200 con forma inesperada",
            contract_id=contract_id,
            payload_type=type(payload).__name__,
            payload_keys=list(payload.keys()) if isinstance(payload, dict) else None,
        )
        return ContractDebtResult(tiene_deuda=False, notes=[])

    def _parse_note(self, n: dict) -> RawNote:
        raw_concepts = n.get("concepts") or []
        concepts = [
            self._parse_concept(c) for c in raw_concepts if isinstance(c, dict)
        ]
        return RawNote(
            id=self._opt_str(n.get("id")) or "",
            amount=to_decimal(n.get("amount")),
            start_date=self._opt_str(n.get("start_date")),
            end_date=self._opt_str(n.get("end_date")),
            concepts=concepts,
        )

    def _parse_concept(self, c: dict) -> RawConcept:
        mid = c.get("concept_motive_id")
        mid = str(mid) if mid not in (None, "") else None
        return RawConcept(
            concept_motive_id=mid,
            amount=to_decimal(c.get("amount")),
            raw=dict(c),
        )

    @staticmethod
    def _opt_str(v) -> str | None:
        return str(v) if v is not None else None
