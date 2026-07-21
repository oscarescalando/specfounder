# TASKS — Microservicio de Deuda/Factorización de Contratos

> Checklist derivado de `SPEC.md`. `[P]`=Python/FastAPI · `[L]`=Laravel/Octane · `[Shared]`=ambos/neutral.
> Cada tarea traza a su sección del SPEC.

## Fase 0 — Fundamentos y paridad
- [ ] [Shared] Constantes/`enum`: `DECIMALS_4=4`, `DECIMALS_6=6`, `IGTF=0.03` — *(cubre S3)*
- [ ] [Shared] Utilidad decimal: `truncar(n, 4|6)` y `redondear(n, 4|6)` con toggle por env `ROUND_MODE` — *(cubre S3)*
- [ ] [Shared] Esquema de config/env: URLs, credenciales BD#1/#2, timeouts, rate-limit, master admin — *(cubre S5/S6)*
- [ ] [Shared] Suite de conformidad JSON: casos dorados (input `contract_id` + mocks → `{totales,detalles}` exacto), con límite `50×0.905423=45.2711` — *(cubre S3, ADR-0001)*
- [ ] [P] Scaffold FastAPI + estructura modular — *(cubre S5)*
- [ ] [L] Scaffold Laravel + Octane + estructura modular — *(cubre S5)*

## Fase 1 — Núcleo: cálculo + API de deuda
- [ ] [Shared] Cliente `getcontractdebt`: GET con body `{contract_id}`, headers, parse strings→decimal, manejo `200`/"Debt Not Exist"/`500` — *(cubre S4, S5 APIs)*
- [ ] [Shared] Tasa del día: BD `exchange_rate_responses` (date=hoy, `id DESC`, `origin="BD"`); fallback API `getexchangerate` (parse `created_at`→Y-m-d, `origin="api"`) — *(cubre S3/S4)*
- [ ] [Shared] Factor: resolver primer `concept_motive_id` válido; consultar `aradial_services` (`recurrency="Si"`→`rate`) — *(cubre S3)*
- [ ] [Shared] Cálculo por nota: factor(6dec), factorizado(4dec), IGTF(4dec), `monto_en_bs`, `monto_en_bs_base`; aplicar a conceptos — *(cubre S3)*
- [ ] [Shared] Ensamblar `{totales, detalles}` con `tasa_factor` condicional (sólo si todas las notas comparten factor) — *(cubre S3)*
- [ ] [P][L] Endpoint `GET /debt/{contract_id}` → `200 {totales,detalles}`; "Debt Not Exist" → `200` con `tiene_deuda:false` — *(cubre S3)*
- [ ] [P][L] Body de error uniforme `{error:{code,message}}` + códigos `401/403/429/502/503/500` — *(cubre S3)*
- [ ] [Shared] Timeouts configurables + 2 reintentos con backoff (sólo transitorios) — *(cubre S4, ADR-0004)*

## Fase 2 — Seguridad: tokens + rate-limit
- [ ] [Shared] Modelo/tabla de tokens: consumidor, token hasheado, vigencia, estado — *(cubre S3 módulo tokens, ADR-0002)*
- [ ] [P][L] Validación de token en `GET /debt` (existe / no expirado / no revocado) — *(cubre S3, S2)*
- [ ] [P][L] Admin `/admin/tokens`: `POST/GET/DELETE/PATCH` + master credential (env) + sólo red interna — *(cubre S3)*
- [ ] [P][L] Rate-limit por consumidor (Redis) + validar origen; excedido → `429` — *(cubre S6, SC-4)*

## Fase 3 — Rendimiento y operación
- [ ] [Shared] Caché Redis: tasa del día (TTL diario), aradial por motive (~5–15 min), validación de token (~30s–1min) + blacklist de revocados; `getcontractdebt` **sin** caché — *(cubre S5, ADR-0003)*
- [ ] [P][L] Observabilidad: logs estructurados + traza por llamada externa + métricas (p95, error-rate, cache hit/miss, 429) — *(cubre S6)*
- [ ] [P][L] Dockerfile + manifiestos Kubernetes + escalado horizontal — *(cubre S6)*
- [ ] [Shared] Pruebas de carga vs objetivo ~5.000 simultáneas (p95 ≤ 400 ms) — *(cubre SC-2)*

## Cierre de calidad
- [ ] [Shared] Ambas implementaciones pasan la **suite de conformidad** al 100% — *(cubre SC-1, ADR-0001)*
- [ ] [Shared] Revisión final: ninguna tarea contradice `SPEC.md` / `CONTEXT.md` / `docs/adr/`.
