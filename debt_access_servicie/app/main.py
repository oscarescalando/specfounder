"""Fábrica de la aplicación FastAPI.

- `lifespan`: crea los pools (3 engines MySQL, Redis, httpx), los clientes, el
  `DebtService` y los monta en `app.state` (que leen las dependencias de auth,
  rate-limit y admin). Cierra todo al apagar.
- Handlers: `AppError` → `{error:{code,message}}` con su status; validación de
  FastAPI → 422 `VALIDATION_ERROR`; cualquier otra `Exception` → 500 sin filtrar
  internals (log con traza).
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .api.admin import router as admin_router
from .api.debt import router as debt_router
from .cache.redis import RedisCache
from .clients.aradial import AradialClient
from .clients.contractdebt import ContractDebtClient
from .clients.exchangerate import ExchangeRateApiClient
from .clients.http import build_http_client
from .clients.rate_resolver import RateResolver
from .config import Settings, get_settings
from .db.session import Database
from .errors import AppError
from .logging_setup import configure_logging, get_logger
from .services.debt_service import DebtService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = get_settings()
    configure_logging(json_output=(settings.app_env == "prod"))
    log = get_logger("main")

    db = Database(settings)
    cache = RedisCache(settings)
    http = build_http_client(settings)

    contractdebt = ContractDebtClient(http, settings)
    exrate_api = ExchangeRateApiClient(http, settings)
    rate_resolver = RateResolver(db.rate_session, exrate_api, cache, settings)
    aradial = AradialClient(db.aradial_session, cache, settings)
    debt_service = DebtService(contractdebt, rate_resolver, aradial, settings)

    app.state.settings = settings
    app.state.db = db
    app.state.cache = cache
    app.state.http = http
    app.state.debt_service = debt_service

    log.info(
        "servicio iniciado",
        env=settings.app_env,
        round_mode=settings.round_mode,
        rate_db=settings.db_rate_url.split("@")[-1] if "@" in settings.db_rate_url else settings.db_rate_url,
    )
    try:
        yield
    finally:
        await http.aclose()
        await cache.close()
        await db.dispose()
        log.info("servicio detenido")


def create_app() -> FastAPI:
    app = FastAPI(title="debt_access_servicie", version="1.0.0", lifespan=lifespan)

    @app.exception_handler(AppError)
    async def _app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status, content=exc.to_payload())

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Parámetro de entrada inválido",
                }
            },
        )

    @app.exception_handler(Exception)
    async def _unexpected_handler(request: Request, exc: Exception) -> JSONResponse:
        get_logger("main").exception(
            "error inesperado",
            path=request.url.path,
            error=type(exc).__name__,
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Error inesperado del servicio",
                }
            },
        )

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(debt_router)
    app.include_router(admin_router)
    return app


app = create_app()
