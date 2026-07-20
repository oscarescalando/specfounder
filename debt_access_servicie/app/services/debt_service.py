"""Orquestación de la consulta de deuda transformada (SPEC §4 happy + error paths).

Pipeline:
  1. `getcontractdebt` → deuda cruda (502 si la fuente cae).
  2. tasa del día: caché → BD → API (503 si ambas fallan).
  3. "Debt Not Exist" → 200 con totales en cero (tasa_del_día incluida).
  4. factor por motive: primer `concept_motive_id` válido de cada nota → aradial
     (sin registro → no aplica; BD caída → 503 fail-safe).
  5. `calc.assemble` produce `{totales, detalles}`.

Todos los errores de dependencia ya son `AppError` (502/503) y suben hasta el
handler de `main.py`, que los traduce a `{error:{code,message}}`.
"""
from __future__ import annotations

from ..clients.aradial import AradialClient
from ..clients.contracts import ContractDebtResult
from ..clients.contractdebt import ContractDebtClient
from ..clients.rate_resolver import RateResolver
from ..config import Settings
from ..domain.calc import assemble, resolve_motive
from ..domain.schemas import DebtResponse
from ..logging_setup import get_logger


class DebtService:
    """Orquesta las fuentes y el cálculo para `GET /debt/{contract_id}`."""

    def __init__(
        self,
        contractdebt_client: ContractDebtClient,
        rate_resolver: RateResolver,
        aradial_client: AradialClient,
        settings: Settings,
    ) -> None:
        self._debt = contractdebt_client
        self._rate = rate_resolver
        self._aradial = aradial_client
        self._s = settings
        self._log = get_logger("services.debt")

    async def get_debt(self, contract_id: int) -> DebtResponse:
        self._log.info("consulta de deuda", contract_id=contract_id)

        # 1. Fuente de deuda (502 si persiste el fallo).
        result: ContractDebtResult = await self._debt.get(contract_id)

        # 2. Tasa del día (503 si BD y API fallan). Se resuelve siempre: incluso
        #    sin deuda, totales.tasa_del_dia forma parte del contrato.
        rate = await self._rate.resolve_today()

        # 3. "Debt Not Exist" → 200 con detalles [] y totales en cero.
        if not result.tiene_deuda:
            self._log.info("sin deuda (Debt Not Exist)", contract_id=contract_id)
            return assemble([], rate, {}, self._s)

        # 4. Resolver factor por motive (uno por nota: el primer motive válido).
        #    Motives None (sin concepto válido) → no aplica factor en assemble.
        motives = {resolve_motive(n) for n in result.notes}
        factor_by_motive = {}
        for motive in motives:
            if motive is None:
                continue
            # 503 si la BD aradial cae (≠ sin registro, que es no-aplica).
            factor_by_motive[motive] = await self._aradial.resolve(motive, rate.rate)

        # 5. Ensamblar {totales, detalles}.
        response = assemble(result.notes, rate, factor_by_motive, self._s)
        self._log.info(
            "deuda transformada",
            contract_id=contract_id,
            notas=len(response.detalles),
            tasa_del_dia=response.totales.tasa_del_dia,
            tasa_factor=response.totales.tasa_factor,
        )
        return response
