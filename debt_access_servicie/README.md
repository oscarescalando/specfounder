# debt_access_servicie

Microservicio que devuelve la **deuda procesada de un contrato** (factorizada, con IGTF y convertida a bolívares), orquestando **1 API externa + 2 bases de datos MySQL** y centralizando todo el cálculo financiero.

> Implementación **Python/FastAPI** del SPEC (`../SPEC.md`, `../CONTEXT.md`, `../docs/adr/`).
> Es la primera de una doble implementación Python + Laravel (ADR-0001); la suite de conformidad (`conformance/`) es el contrato neutral que ambas deben satisfacer.

---

## Tabla de contenidos
- [Qué hace](#qué-hace)
- [Arquitectura](#arquitectura)
- [Requisitos](#requisitos)
- [Puesta en marcha (local)](#puesta-en-marcha-local)
- [Alternativa Docker](#alternativa-docker)
- [Motor de base de datos (selección multi-motor)](#motor-de-base-de-datos-selección-multi-motor)
- [API](#api)
- [Gestión de tokens por CLI](#gestión-de-tokens-por-cli)
- [Autenticación y autorización](#autenticación-y-autorización)
- [Códigos de error](#códigos-de-error)
- [Reglas de cálculo](#reglas-de-cálculo)
- [Ejemplo real (contrato 176)](#ejemplo-real-contrato-176)
- [Pruebas](#pruebas)
- [Variables de entorno](#variables-de-entorno)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Notas de seguridad](#notas-de-seguridad)
- [Desviaciones del SPEC](#desviaciones-del-spec)

---

## Qué hace

Recibe un `contract_id` y devuelve la deuda **transformada** en dos partes:

- **`totales`**: sumatorias (monto original, factorizado, IGTF original/factorizado, monto en Bs y Bs base), la `tasa_del_día` y —sólo si todas las notas comparten factor— la `tasa_factor`.
- **`detalles`**: una entrada por nota (monto original/factorizado, IGTF, `aplica_factor`, tasas, montos en Bs/Bs base, `start_date`, `end_date` y los `concepts[]` con su `monto_factorizado`).

Consulta la deuda cruda en la API externa `getcontractdebt`, resuelve la **tasa del día** (BD con *fallback* a API) y el **factor** del catálogo `aradial_services`, y aplica el cálculo con aritmética **decimal** (nunca flotante). Incluye **tokens auto-gestionados**, **rate-limit** y **caché Redis**.

## Arquitectura

- **FastAPI** async + **uvicorn** (gunicorn en Docker).
- **3 conexiones de BD**: las 2 externas de sólo lectura son **MySQL** (`mivnet4` aradial, `caja_v2` tasas, async `aiomysql`); la BD de tokens (RW) es **agnóstica del motor** (`mysql`/`postgresql`/`sqlite`/`mssql`) — ver [Motor de base de datos](#motor-de-base-de-datos-selección-multi-motor).
- **Redis** (caché de tasa/factor/token + contadores de rate-limit + blacklist de revocados). `getcontractdebt` **sin caché** (deuda en tiempo real).
- **Resiliencia fail-safe** (ADR-0004, corrección > disponibilidad): 2 reintentos con backoff sólo para transitorios; 502/503 ante caídas.
- **Migraciones Alembic** (síncrono; driver según motor) para las tablas de tokens; esquema portable entre los 4 motores.

```
Cliente ──Bearer──▶ GET /debt/{contract_id}
                     │ 1. valida token + rate-limit (Redis)
                     ▼
              getcontractdebt (POST, API externa) ──┐ 502 si cae
                     │ 2. tasa del día               │
              BD caja_v2 ──fail──▶ API getexchangerate ──┐ 503 si ambas fallan
                     │ 3. factor por motive             │
              BD mivnet4.aradial_services ────────────────┤ 503 si cae (≠ sin registro)
                     │ 4. cálculo decimal (domain.calc)
                     ▼
              { totales, detalles }
```

## Requisitos

- Python **3.11+** (probado en 3.13).
- **MySQL** accesible para las 2 BD externas de sólo lectura (`mivnet4`, `caja_v2`).
- Para la **BD de tokens** (`debt_access_servicie`) elige el motor: `mysql` (por defecto), `postgresql`, `sqlite` o `mssql`.
- **Redis**.
- (Opcional) Acceso de red a la API externa `http://172.30.89.28/api`.

## Puesta en marcha (local)

```bash
cd debt_access_servicie

# 1) Entorno virtual + dependencias
make venv
make install-dev          # runtime + pruebas; o `make install` sólo runtime

# 2) Configura el entorno (copia y edita)
cp .env.example .env      # ajusta URLs/credenciales/pepper; .env NO se versiona

# 3) Migra la BD de tokens (crea consumers + tokens)
make migrate

# 4) Siembra tokens de prueba (3 tokens planos conocidos)
make seed

# 5) Levanta el servicio
make run-dev              # http://127.0.0.1:8000  (--reload)
```

**Tokens de prueba sembrados** (para desarrollo):

| Token plano | Estado | Uso |
|---|---|---|
| `dev-token-valid-0001` | vigente (`internal-svc`) | llamadas válidas |
| `dev-token-expired-0002` | expirado | probar `401 TOKEN_EXPIRED` |
| `dev-token-revoked-0003` | revocado (+ blacklist) | probar `401 TOKEN_REVOKED` |

Comprueba la API externa real: `make probe`.

### Ejemplo rápido

```bash
curl -H "Authorization: Bearer dev-token-valid-0001" \
     http://127.0.0.1:8000/debt/176
```

## Alternativa Docker

```bash
make docker-up            # app + redis + tokens-db (mysql:8)
```

`docker-compose.yml` expone:
- **app** en `:8000`,
- **redis** en `:6379` (persistencia AOF),
- **tokens-db** (MySQL) en `:3307` del host (para no chocar con el MySQL local).

`mivnet4` y `caja_v2` se leen del MySQL del host vía `host.docker.internal:3306` (`extra_hosts: host-gateway`). Si usas el `tokens-db` del compose, las URLs de tokens ya apuntan a `tokens-db:3306`. El contenedor corre `alembic upgrade head` (best-effort) al arrancar.

> El demonio de Docker debe estar corriendo (`docker compose config --quiet` valida la configuración sin levantar).

## Motor de base de datos (selección multi-motor)

La **BD de tokens/consumers** es agnóstica del motor: `mysql` · `postgresql` · `sqlite` · `mssql`. El motor se elige por el **scheme de la URL** en `DB_TOKENS_URL` (runtime async) y `DB_SYNC_TOKENS_URL` (Alembic/scripts). Las 2 BD externas de sólo lectura (`DB_ARADIAL_URL`, `DB_RATE_URL`) son **siempre MySQL** (sistemas externos fijos).

| Motor | `DB_TOKENS_URL` (async) | `DB_SYNC_TOKENS_URL` (Alembic) | Driver |
|---|---|---|---|
| MySQL (default) | `mysql+aiomysql://...` | `mysql+pymysql://...` | `aiomysql` + `PyMySQL` |
| PostgreSQL | `postgresql+asyncpg://...` | `postgresql+psycopg2://...` | `asyncpg` + `psycopg2` |
| SQLite | `sqlite+aiosqlite:///ruta.db` | `sqlite:///ruta.db` | `aiosqlite` + `sqlite3` (stdlib) |
| SQL Server | `mssql+aioodbc://...` | `mssql+pyodbc://...` | `aioodbc` + `pyodbc` (requiere Microsoft ODBC Driver 17/18) |

```bash
# Ejemplo: apuntar la BD de tokens a SQLite
DB_TOKENS_URL=sqlite+aiosqlite:///./debt_access_servicie.db \
DB_SYNC_TOKENS_URL=sqlite:///./debt_access_servicie.db \
  make migrate
```

> Instala sólo el driver del motor que uses (ver `requirements.txt`). La migración y los modelos son portables (probados en SQLite + MySQL); el dialecto se valida al arrancar (`mysql|postgresql|sqlite|mssql`).

## API

### `GET /debt/{contract_id}` — consumo (requiere token)

```bash
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/debt/176
```

`200` → `{ "tiene_deuda": bool, "totales": {...}, "detalles": [...] }`.
Contrato sin deuda → `200` con `tiene_deuda:false`, `detalles:[]`, totales en cero (pero `tasa_del_dia` presente).

### `/admin/tokens` — administración (Basic + red interna)

Cabecera: `Authorization: Basic base64(admin:admin)` (credencial maestra de `.env`).

| Método | Ruta | Acción |
|---|---|---|
| `POST` | `/admin/tokens` | Crea consumer (si no existe) + token; revoca tokens previos del consumer (rotación). **Devuelve el token plano una sola vez.** |
| `GET` | `/admin/tokens` | Lista tokens (sin el plano). |
| `DELETE` | `/admin/tokens/{id}` | Revoca (escribe `revoked_at` + blacklist Redis). |
| `PATCH` | `/admin/tokens/{id}` | Actualiza `expires_at` y/o `is_active`. |

```bash
BASIC=$(printf 'admin:admin' | base64)
# crear
curl -X POST -H "Authorization: Basic $BASIC" -H "Content-Type: application/json" \
     -d '{"consumer_name":"mi-servicio","origin_type":"external","expires_in_days":90}' \
     http://127.0.0.1:8000/admin/tokens
# listar
curl -H "Authorization: Basic $BASIC" http://127.0.0.1:8000/admin/tokens
```

### Gestión de tokens por CLI

Además de `/admin/tokens`, hay **scripts** para crear/renovar/revocar tokens desde la línea de comandos (usan el engine síncrono e invalidan la caché Redis best-effort). Mismas invariantes que la API: rotación «un token vigente por consumer» y el token plano se muestra **una sola vez** al crear.

| Comando | Acción |
|---|---|
| `make token-create ARGS="internal-svc --days 30"` | Crea token para un consumer (alias `--user`); rota el vigente previo. |
| `make token-renew ARGS="<id> --days 10"` | Actualiza el vencimiento (`--days` o `--expires-at=2027-01-01T00:00:00Z`). |
| `make token-revoke ARGS="<id>"` | Revoca **soft** (`revoked_at` + `is_active=false`). |
| `make token-revoke ARGS="<id> --force"` | **Elimina** la fila físicamente (irreversible). |

```bash
python scripts/create_token.py internal-svc --origin internal --days 30
python scripts/renew_token.py   1 --days 10
python scripts/revoke_token.py  1            # soft
python scripts/revoke_token.py  1 --force    # físico
```

### `GET /health`

`{"status":"ok"}`. Documentación interactiva en `/docs` (Swagger) y `/redoc`.

## Autenticación y autorización

- **Consumo (`GET /debt`)**: un **token por consumidor** (Bearer), registrado y con vigencia (`expires_at`). Se valida por **hash** (HMAC-SHA256 + *pepper*); los vencidos/revocados se rechazan (`401`). La validación se cachea ~30 s en Redis; los revocados entran a una **blacklist**.
- **Administración (`/admin/tokens`)**: credencial **maestra Basic** (env) **+ sólo red interna** (CIDR). El consumidor externo nunca llega a `/admin`.
- **Rate-limit**: por consumidor + techo global, contadores en Redis; excedido → `429`.

## Códigos de error

Toda error usa `{ "error": { "code", "message" } }` (mensaje en español, `code` estable).

| code | HTTP | Cuándo |
|---|---|---|
| `TOKEN_INVALID` | 401 | token inexistente / mal formado / inactivo |
| `TOKEN_EXPIRED` | 401 | `expires_at` vencido |
| `TOKEN_REVOKED` | 401 | token en blacklist / `revoked_at` |
| `ADMIN_UNAUTHORIZED` | 401 | credencial maestra Basic incorrecta |
| `ADMIN_NETWORK_FORBIDDEN` | 403 | `/admin` desde fuera de la red interna |
| `RATE_LIMIT_EXCEEDED` | 429 | excede el límite por consumidor o global |
| `DEBT_SOURCE_UNAVAILABLE` | 502 | `getcontractdebt` cae tras reintentos |
| `RATE_UNAVAILABLE` | 503 | BD de tasa **y** API de tasa fallan |
| `FACTOR_SOURCE_UNAVAILABLE` | 503 | `aradial_services` cae (≠ sin registro) |
| `VALIDATION_ERROR` | 422 | `contract_id` no numérico, etc. |
| `INTERNAL_ERROR` | 500 | error inesperado (no filtra internals) |

## Reglas de cálculo (SPEC §3)

Aritmética **decimal**; truncado por defecto (`ROUND_MODE=truncate`, `ROUND_DOWN`), redondeo (`ROUND_HALF_UP`) por entorno.

- **Factor** = `tasa_aradial / tasa_del_día` → **6 dec** (truncado **antes** de multiplicar).
- **Monto factorizado** = `factor × amount` → **4 dec** (si no aplica, = original).
- **IGTF** = `× 0.03` sobre original y sobre factorizado → **4 dec**.
- **`monto_en_bs`** = `factorizado × tasa_del_día` → 4 dec.
- **`monto_en_bs_base`** = ¿aplica factor? `original × tasa_factor` : `original × tasa_del_día` → 4 dec.
- Constantes: `DECIMALS_4=4`, `DECIMALS_6=6`, `IGTF=0.03`.
- **Resolución del motivo**: primer `concept_motive_id` válido (`null`/`""`/`"0"` → siguiente; todos inválidos → no aplica). `aradial_services.recurrency="Si"` → aplica con `rate`; si no, no aplica. Sin registro → no aplica (montos originales); **BD caída → 503**.

> **`tasa_factor` = tasa del catálogo aradial** (p. ej. `"634"`), **no** el ratio. Es la única lectura consistente con `monto_en_bs_base = original × tasa_factor`. El ratio interno (p. ej. `0.893343`) no se expone.
> `totales.tasa_factor` aparece **sólo si todas las notas comparten** el mismo factor; si no, se omite y cada nota lleva el suyo.

## Ejemplo real (contrato 176)

Datos reales (tasa BCV del día `709.6935`; aradial motive `41` "VNET 1 GIGA" → `recurrency=Si`, `rate=634`):

```
factor = 634 / 709.6935 = 0.893343   (6 dec trunc)

nota 4695647 (50.0000):
  monto_factorizado = 44.6671    IGTF_original = 1.5000    IGTF_factorizado = 1.3400
  tasa_factor = 634   monto_en_bs = 31699.9505   monto_en_bs_base = 31700.0000
```

El contrato 176 tiene 4 notas; una de ellas **no aplica factor**, por lo que `totales.tasa_factor` es `null` (cada nota lleva el suyo). Latencia observada con caché caliente: **~50 ms** (objetivo SC-2: p95 ≤ 400 ms, ideal < 120 ms).

## Pruebas

```bash
make conform            # suite de conformidad (casos dorados JSON; guardián de SC-1)
make test-unit          # decimales, cálculo, conformidad, tokens y comandos CLI (puros, <1s)
make test               # toda la suite
make probe              # sondea la API externa real (resuelve método/paths)
make lint               # ruff
```

La **suite de conformidad** (`conformance/cases/*.json`) es el contrato neutral que también correrá Laravel (ADR-0001). Incluye el caso `50×0.905423 → 45.2711` (truncate) y `→ 45.2712` (round), que distingue ambas políticas.

## Variables de entorno

Definidas en `.env` (ver `.env.example`). Clave:

| Variable | Default | Descripción |
|---|---|---|
| `ROUND_MODE` | `truncate` | `truncate` o `round` |
| `GETCONTRACTDEBT_URL` | `http://172.30.89.28/api/getcontractdebt` | fuente de deuda (POST) |
| `GETCONTRACTDEBT_METHOD` | `POST` | la API real exige POST |
| `GETCONTRACTDEBT_TIMEOUT` / `_RETRIES` | `3.0` / `2` | timeout (s) y reintentos |
| `GETEXCHANGERATE_URL` | `http://172.30.89.28/api/getexchangerate` | fuente de tasa (fallback) |
| `DB_ARADIAL_URL` | `mysql+aiomysql://dev:root@127.0.0.1:3306/mivnet4` | aradial (RO) |
| `DB_RATE_URL` | `mysql+aiomysql://dev:root@127.0.0.1:3306/caja_v2` | tasas (RO) |
| `DB_TOKENS_URL` | `mysql+aiomysql://dev:root@127.0.0.1:3306/debt_access_servicie` | tokens (RW) |
| `DB_SYNC_TOKENS_URL` | `mysql+pymysql://...debt_access_servicie` | Alembic (DDL síncrono) |
| `REDIS_URL` | `redis://localhost:6379/0` | caché/rate-limit/blacklist |
| `TOKEN_PEPPER` | `DEV_LOCAL_PEPPER_CHANGE_ME` | **¡estable por entorno!** rotar invalida los hashes |
| `ADMIN_MASTER_USER` / `_PASSWORD` | `admin` / `admin` | credencial Basic de `/admin` |
| `INTERNAL_CIDRS` | `127.0.0.0/8,10.0.0.0/8,...` | CIDRs permitidos para `/admin` |
| `RATE_LIMIT_PER_CONSUMER_PER_MIN` / `_GLOBAL_PER_MIN` | `120` / `6000` | techos del rate-limit |

> **BD de tokens multi-motor**: `DB_TOKENS_URL` y `DB_SYNC_TOKENS_URL` admiten `mysql`, `postgresql`, `sqlite` y `mssql` (validado al arrancar). Ver [Motor de base de datos](#motor-de-base-de-datos-selección-multi-motor) y `.env.example`.

## Estructura del proyecto

```
debt_access_servicie/
├── app/
│   ├── main.py                  # fábrica FastAPI + lifespan + handlers
│   ├── config.py                # Settings (pydantic-settings, .env)
│   ├── constants.py  decimals.py  errors.py  security.py  cli_tokens.py  logging_setup.py
│   ├── db/{session.py,models.py}        # 3 engines async + modelos
│   ├── domain/{schemas.py,calc.py}      # cálculo puro (SC-1)
│   ├── clients/{http,contractdebt,exchangerate,rate_resolver,aradial}.py
│   ├── cache/redis.py           # tasa/factor/token/blacklist/rate-limit
│   ├── auth/{tokens.py,admin_guard.py}
│   ├── ratelimit/limiter.py
│   ├── services/debt_service.py # orquestación (happy + error paths)
│   └── api/{debt.py,admin.py}
├── conformance/                 # suite neutral (casos JSON + runner)
├── migrations/                  # Alembic (env.py + 0001_init_tokens, portable multi-motor)
├── scripts/{seed_tokens,probe_api,create_token,renew_token,revoke_token}.py  # CLI de tokens
├── tests/{unit,integration}/
├── Dockerfile  docker-compose.yml  alembic.ini  Makefile
├── requirements.txt  requirements-dev.txt  .env.example
```

## Notas de seguridad

- Los tokens se almacenan **hasheados** (HMAC-SHA256 + *pepper*); el plano se devuelve **sólo al crear**.
- El *pepper* y la credencial maestra viven en **variables de entorno** (idealmente un *secret manager* en producción). `.env` está en `.gitignore`.
- Nunca se loggea el token plano. La comparación de la credencial maestra es *anti-timing*.
- `/admin` está restringido a **red interna** (CIDR) además de la credencial Basic.

## Desviaciones del SPEC

Documentadas y dictadas por la realidad de las fuentes (no afectan el contrato de **este** servicio):

1. **`getcontractdebt` es `POST`** (el SPEC asumía *GET con body*). La API real responde `405 Method Not Allowed` a GET; `Allow: POST, OPTIONS`. Método configurable por `GETCONTRACTDEBT_METHOD`.
2. **BD de tasas = `caja_v2`** (el SPEC referenciaba `caja_v1`, que no existe). `exchange_rate_responses` está en `caja_v2`/`mivnet4`/etc. con la misma tasa BCV.
3. **`tasa_factor` interpretado como la tasa del catálogo aradial** (no el ratio), por coherencia con `monto_en_bs_base` y la glosa.

---

> Fuente de verdad: `../SPEC.md`, `../CONTEXT.md`, `../docs/adr/0001..0004.md`, `../PLAN.md`, `../TASKS.md`.
