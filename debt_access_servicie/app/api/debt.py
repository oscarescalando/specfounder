"""Endpoint de consumo `GET /debt/{contract_id}` (SPEC §3).

Dependencias: `rate_limit_dep` autentica el token (401) y aplica el rate-limit
por consumidor (429) antes de ejecutar. El cuerpo de error es uniforme
`{error:{code,message}}` (handler en `main.py`).
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from ..domain.schemas import DebtResponse
from ..ratelimit.limiter import rate_limit_dep

router = APIRouter(tags=["debt"])


@router.get(
    "/debt/{contract_id}",
    response_model=DebtResponse,
    dependencies=[Depends(rate_limit_dep)],
    summary="Deuda transformada de un contrato",
)
async def get_debt(contract_id: int, request: Request) -> DebtResponse:
    service = request.app.state.debt_service
    return await service.get_debt(contract_id)
