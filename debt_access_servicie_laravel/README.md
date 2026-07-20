# debt_access_servicie_laravel

Implementación **Laravel 13** del microservicio de deuda — segunda implementación (ADR-0001), en **paridad exacta** con la versión Python (`../debt_access_servicie/`). Ambas corren la **misma suite de conformidad** (`conformance/cases/*.json`) y producen salidas idénticas.

> Fuente de verdad: `../SPEC.md`, `../CONTEXT.md`, `../docs/adr/`.

---

## Tabla de contenidos
- [Qué es](#qué-es)
- [3 modos de ejecución](#3-modos-de-ejecución)
- [Puesta en marcha local (plain)](#puesta-en-marcha-local-plain)
- [Docker](#docker)
- [Octane](#octane)
- [Motor de base de datos (selección multi-motor)](#motor-de-base-de-datos-selección-multi-motor)
- [API](#api)
- [Gestión de tokens por CLI](#gestión-de-tokens-por-cli)
- [Paridad con Python](#paridad-con-python)
- [Pruebas](#pruebas)
- [Variables de entorno](#variables-de-entorno)
- [Estructura](#estructura)
- [Notas / desviaciones](#notas--desviaciones)

## Qué es

`GET /debt/{contract_id}` devuelve la deuda **transformada** (factorizada, IGTF, Bs) orquestando la API externa `getcontractdebt` + 2 BD MySQL externas (sólo lectura); la BD de tokens es **multi-motor** (`mysql`/`pgsql`/`sqlite`/`sqlsrv`). Tokens auto-gestionados, rate-limit y caché Redis. Aritmética **decimal (bcmath)** — nunca float. Código **Octane-safe** (facades, sin estado estático mutable).

## 3 modos de ejecución

| Modo | Comando | Cuándo |
|---|---|---|
| **Plain (sin Octane)** | `php artisan serve --port 8001` | desarrollo local (Herd/PHP) |
| **Octane (swoole)** | `php artisan octane:start --server=swoole` | alto rendimiento (requiere extensión swoole) |
| **Docker** | `make docker-plain` / `make docker-octane` | despliegue contenerizado |

El **mismo código** corre en los tres; Octane-safety garantizada por uso de facades.

## Puesta en marcha local (plain)

```bash
cd debt_access_servicie_laravel
cp .env.example .env          # si no existe; ajusta credenciales
php artisan key:generate      # si falta APP_KEY
composer install              # dependencias (incluye laravel/octane)

php artisan migrate --force   # crea consumers + tokens (BD según DB_CONNECTION)
php artisan db:seed --force   # siembra 3 tokens de prueba
php artisan serve --port 8001 # http://127.0.0.1:8001
```

Prueba rápida:
```bash
curl -H "Authorization: Bearer dev-token-valid-0001" http://127.0.0.1:8001/debt/176
```

**Tokens de prueba** (idénticos/intercambiables con Python — los hashes HMAC coinciden):

| Token plano | Estado |
|---|---|
| `dev-token-valid-0001` | vigente (`internal-svc`) |
| `dev-token-expired-0002` | expirado → 401 `TOKEN_EXPIRED` |
| `dev-token-revoked-0003` | revocado → 401 `TOKEN_REVOKED` |

## Docker

```bash
make docker-plain    # perfil plain: app (artisan serve) + redis + tokens-db
make docker-octane   # perfil octane: app (swoole) + redis + tokens-db
```

`docker-compose.yml` (perfiles `plain`/`octane`/`infra`):
- `app` / `app-octane` (puerto 8001),
- `redis:7-alpine` (puerto 6380),
- `tokens-db` MySQL 8 (puerto **3308** del host, crea `debt_access_servicie_laravel`).

`mivnet4` y `caja_v2` se leen del MySQL del host vía `host.docker.internal:3306`. El entrypoint ejecuta `migrate --force` al arrancar (salvo `RUN_MIGRATIONS=0`).

> Requiere el demonio Docker corriendo. `docker compose config --quiet` valida sin levantar.

## Octane

```bash
composer require laravel/octane       # ya incluido
php artisan octane:start --server=swoole --port 8001
# o frankenphp: OCTANE_SERVER=frankenphp php artisan octane:start
```

- Config en `config/octane.php` (cache-table `octane_cache`, `OCTANE_SERVER` para elegir servidor).
- **Local sin swoole**: `pecl install swoole` o usa `make docker-octane` (imagen con swoole). Sin la extensión, Octane avisa *"The Swoole extension is missing."*
- `Dockerfile.octane` instala swoole (`pecl install swoole`) y arranca `octane:start --server=swoole`.

## Motor de base de datos (selección multi-motor)

La **BD de tokens/consumers** es agnóstica del motor: `mysql` · `pgsql` · `sqlite` · `sqlsrv`. Se elige con `DB_CONNECTION` (`.env`); las migraciones y los modelos usan la **conexión por defecto**. Las 2 BD externas de sólo lectura (`mysql_aradial` → `mivnet4`, `mysql_rate` → `caja_v2`) son **siempre MySQL** (sistemas externos fijos).

| `DB_CONNECTION` | Driver | Extensión PHP | Notas |
|---|---|---|---|
| `sqlite` (default) | sqlite | `pdo_sqlite` | sin servidor; idóneo para tests/dev |
| `mysql` | mysql | `pdo_mysql` | MySQL 8 |
| `pgsql` | pgsql | `pdo_pgsql` | PostgreSQL |
| `sqlsrv` | sqlsrv | `pdo_sqlsrv` | SQL Server (requiere Microsoft ODBC Driver 17/18) |

```bash
# Ejemplo: apuntar la BD de tokens a PostgreSQL
# DB_CONNECTION=pgsql  DB_HOST=...  DB_PORT=5432  DB_DATABASE=debt_access_servicie_laravel ...
php artisan migrate --force
```

> Migraciones y modelos son portables (probados en SQLite + MySQL). Los tests corren sobre SQLite in-memory (`phpunit.xml`, `RefreshDatabase`).

## API

Idéntica a la versión Python (ver `../debt_access_servicie/README.md` para el detalle completo):

- `GET /debt/{contract_id}` (Bearer token) → `{tiene_deuda, totales, detalles}`.
- `POST/GET/DELETE/PATCH /admin/tokens` (Basic + red interna).
- `GET /health`.
- Errores uniformes `{error:{code,message}}` (español + code): `TOKEN_INVALID/EXPIRED/REVOKED` 401, `ADMIN_UNAUTHORIZED/NETWORK_FORBIDDEN` 401/403, `RATE_LIMIT_EXCEEDED` 429, `DEBT_SOURCE_UNAVAILABLE` 502, `RATE_UNAVAILABLE`/`FACTOR_SOURCE_UNAVAILABLE` 503, `NOT_FOUND`/`INVALID_INPUT` 404/400.

## Gestión de tokens por CLI

Comandos Artisan para crear/renovar/revocar tokens. Consumen el mismo `App\Services\TokenService` que el controlador (misma lógica: rotación «un token vigente por consumer», hash HMAC, invalidación de caché). El token plano se muestra **una sola vez** al crear.

| Comando | Acción |
|---|---|
| `php artisan token:create internal-svc --origin=internal --days=30` | Crea token para un consumer (rota el vigente previo). |
| `php artisan token:renew 12 --days=10` | Actualiza el vencimiento (`--days` o `--expires-at=2027-01-01T00:00:00Z`). |
| `php artisan token:revoke 12` | Revoca **soft** (`revoked_at` + `is_active=false`). |
| `php artisan token:revoke 12 --force --yes` | **Elimina** la fila físicamente (`--yes` omite el prompt). |

> `--force` pide confirmación en CLI interactivo; en `Artisan::call` (no interactivo) o con `--yes` procede sin preguntar.

## Paridad con Python

La **suite de conformidad** (`conformance/cases/*.json`, compartida) es el contrato neutral:
```bash
php artisan debt:conform     # 3 casos dorados (contrato 176 real + truncate vs round)
```
- Motor de cálculo: `app/Domain/Debt/Calc.php` + `app/Support/Decimal.php` (bcmath).
- `getcontractdebt` es **POST**; `tasa_factor` = tasa del catálogo aradial (no el ratio). Ver `../debt_access_servicie/README.md` (desviaciones del SPEC).
- **Paridad verificada extremo a extremo**: pipeline completo (parseo → tasa BD real → aradial BD real → cálculo) reproduce los 14 anclajes del caso dorado (factor `0.893343`, factorizado `44.6671`, `tasa_factor 634`, totales, Bs…) idénticos a Python.
- Tokens **intercambiables**: `hash_hmac('sha256', token, pepper)` con el mismo pepper produce hashes idénticos en ambas implementaciones.

## Pruebas

```bash
php artisan test             # suite completa (Decimal, Calc, conformidad, tokens y comandos CLI)
php artisan debt:conform     # suite de conformidad (paridad)
php artisan route:list       # rutas
```

Tests: `tests/Unit/{DecimalTest,CalcTest}.php` + `tests/Feature/{ConformityTest,TokenCommandTest,AdminTokenControllerTest}.php` (conformidad, comandos `token:create`/`renew`/`revoke` y CRUD de `/admin/tokens` sobre SQLite in-memory con `RefreshDatabase`).

## Variables de entorno

Definidas en `.env` (ver `config/debt.php`). Clave:

| Variable | Default | Descripción |
|---|---|---|
| `ROUND_MODE` | `truncate` | `truncate` o `round` |
| `GETCONTRACTDEBT_URL` | `http://172.30.89.28/api/getcontractdebt` | fuente de deuda (POST) |
| `GETCONTRACTDEBT_METHOD` | `POST` | la API real exige POST |
| `GETEXCHANGERATE_URL` | `http://172.30.89.28/api/getexchangerate` | fuente de tasa (fallback) |
| `DB_CONNECTION` | `sqlite` | Motor de la BD de tokens: `sqlite`/`mysql`/`pgsql`/`sqlsrv` (las BD externas son siempre MySQL) |
| `DB_DATABASE` | `debt_access_servicie_laravel` | BD de tokens (RW) |
| `DB_ARADIAL_DATABASE` | `mivnet4` | aradial (RO) |
| `DB_RATE_DATABASE` | `caja_v2` | tasas (RO) |
| `REDIS_HOST`/`REDIS_PORT` | `127.0.0.1`/`6379` | caché/rate-limit/blacklist |
| `TOKEN_PEPPER` | `DEV_LOCAL_PEPPER_CHANGE_ME` | **estable por entorno** (igual que Python) |
| `ADMIN_MASTER_USER`/`_PASSWORD` | `admin`/`admin` | credencial Basic de `/admin` |
| `INTERNAL_CIDRS` | `127.0.0.0/8,...` | CIDRs permitidos para `/admin` |
| `RATE_LIMIT_PER_CONSUMER_PER_MIN`/`_GLOBAL` | `120`/`6000` | techos |
| `OCTANE_SERVER` | `swoole` | `swoole`/`frankenphp` |

## Estructura

```
debt_access_servicie_laravel/
├── app/
│   ├── Domain/Debt/{Calc,RawNote,RawConcept,ExchangeRate,FactorResolution,ContractDebtResult}.php
│   ├── Support/{Decimal,TokenHash,CacheKeys}.php
│   ├── Models/{Consumer,Token,AradialService,ExchangeRateResponse}.php
│   ├── Services/{DebtService, TokenService, Clients/{ContractDebt,ExchangeRate,RateResolver,Aradial}Client}.php
│   ├── Http/{Middleware/{TokenAuth,RateLimit,AdminGuard}Middleware, Controllers/{Debt,AdminToken}Controller}.php
│   ├── Exceptions/AppError.php
│   └── Console/Commands/{Conformance,BenchCalc,TokenCreate,TokenRenew,TokenRevoke}Command.php
├── config/{debt,octane,database}.php      # BD de tokens (mysql/pgsql/sqlite/sqlsrv) + 2 RO MySQL + Redis
├── database/{migrations,seeders}/         # consumers + tokens, seeder
├── routes/api.php                          # /debt/{id}, /admin/tokens (raíz)
├── conformance/cases/*.json                # casos dorados (compartidos con Python)
├── tests/{Unit,Feature}/
├── Dockerfile  Dockerfile.octane  docker-compose.yml  Makefile
└── scripts/mock_getcontractdebt.php        # mock para pruebas sin la API real
```

## Notas / desviaciones

- Mismas 3 desviaciones del SPEC que Python (ver `../debt_access_servicie/README.md`): `getcontractdebt`=POST, BD de tasas=`caja_v2`, `tasa_factor`=tasa aradial.
- `/debt/abc` (no numérico): Laravel responde **404** (la ruta usa `where('contract_id','[0-9]+')`); Python responde 422. Diferencia menor en el edge case no numérico (el contrato canónico `/debt/{numérico}` es idéntico).
- La API externa `172.30.89.28` puede no ser alcanzable fuera de la red interna: en ese caso `/debt/{id}` responde **502** (`DEBT_SOURCE_UNAVAILABLE`) — comportamiento fail-safe correcto (ADR-0004). Usa `scripts/mock_getcontractdebt.php` para pruebas locales sin la API real.
- BD de tasas: la tasa se consulta por `date=CURDATE()`; si la del día aún no se cargó, cae al fallback API; si ambos fallan → 503.
