# SPEC — Microservicio de Deuda/Factorización de Contratos

> Especificación neutral de metodología (capa de fundación SDD). Destino: **SDD genérico**
> (`SPEC.md` + `CONTEXT.md` + `docs/adr/`). Fuente de verdad compartida entre el equipo y los agentes de IA.

---

## 1. Visión del Producto
*Qué es, para quién, qué problema resuelve y cómo sabremos que funciona. En lenguaje no técnico.*

- **Visión (≤ 2 párrafos):** Este microservicio existe porque la deuda que un cliente debe vive en una API externa de contratos en bruto (montos en USD), mientras que el negocio la necesita ya transformada: factorizada según el catálogo, convertida a bolívares con la tasa del día y con el IGTF aplicado. Centraliza esa orquestación —una API y dos bases de datos— y todo el cálculo financiero en un único punto confiable, evitando que cada consumidor reimplemente una lógica frágil de múltiples fuentes que se desincroniza y se rompe.

  Su esencia única es ser la **fuente única de la deuda procesada del cliente**: resuelve la tasa del día (base de datos con respaldo en API), aplica el factor de conversión del catálogo cuando corresponde, y devuelve por nota el monto original y factorizado, el IGTF y los montos en Bs y Bs base —en USD y bolívares—. Está pensado para alta demanda concurrente (miles de consultas simultáneas), con validación de origen y control de abuso, y con una arquitectura modular preparada para incorporar nuevas funcionalidades. *(vision_mode=derivada, confirmada)*

- **Usuario principal:** **servicios internos** (máquina-a-máquina) y un **sistema externo** que consume por API (ver S2).
- **Problema que resuelve:** la deuda cruda vive en una API externa en USD; el negocio la necesita transformada (factor + IGTF + Bs) de forma única, confiable y consistente, sin que cada consumidor reimplemente la orquestación multi-fuente.

### Criterios de éxito (medibles, agnósticos de tecnología)
- **SC-1 (corrección):** Toda consulta devuelve monto original, factorizado, IGTF y Bs correctos según las reglas (factor, truncado/redondeo, decimales) en el 100% de los casos verificables.
- **SC-2 (rendimiento):** **p95 ≤ 400 ms** sosteniendo el pico de consultas simultáneas; **media ideal < 120 ms**; a partir de **~1200 ms** de media el rendimiento se considera **ineficiente** (umbral a evitar). El peor caso ocurre en la mayor carga concurrente.
- **SC-3 (disponibilidad):** Si la BD de tasa cae, el servicio sigue respondiendo usando la API de tasa (sin interrupción).
- **SC-4 (seguridad):** Rechaza el 100% de consultas de orígenes no autorizados o que excedan el límite de uso.

### Fuera de alcance (v1)
- **Sólo lectura/transformación:** no paga, no concilia, no modifica ni anula la deuda; sólo la devuelve procesada.
- **No gestiona** clientes, contratos, planes ni catálogo (viven en las fuentes externas).
- **No otros impuestos** además del IGTF, ni otras conversiones de moneda fuera de USD→Bs.
- **No historial/auditoría** de consultas como producto (sí logs operacionales — ver S6 observabilidad).
- **Las funcionalidades futuras** ("se anexarán más") quedan fuera de v1; la arquitectura sí se diseña ahora para acogerlas.

### Supuestos
- Los `amount` llegan como **strings** y debe usarse aritmética **decimal** (no flotante) para no perder precisión. Los montos de **salida** se devuelven también como **strings** (preservar precisión y paridad entre implementaciones).
- `currency_id="840"` ≡ USD; las tasas convierten USD → Bs (VES).
- La API `getcontractdebt` **acepta GET con body** (no estándar — riesgo de implementación).
- La tasa del día cambia una vez al día; el catálogo `aradial_services` cambia con poca frecuencia.
- Una consulta por `contract_id` es de **sólo lectura** (idempotente).

---

## 2. Usuarios y Casos de Uso
*Actores que consumen el servicio (sistemas = actores).*

- **Servicios internos (máquina-a-máquina):** otros microservicios que consultan la deuda procesada de un contrato por `contract_id` y reciben los montos transformados (original, factorizado, IGTF, Bs, Bs base).
- **Sistema externo (vía API, con token):** consume el servicio desde fuera de la red interna; llama por API presentando un token.
- **Acciones comunes a ambos:** consultar deuda de un contrato; obtener la transformación completa por nota.
- **Granularidad de consulta:** una llamada = un `contract_id` (deuda de un contrato). La agregación «deuda total de un cliente» (varios contratos) no entra en v1.
- **Usuario anónimo (no autenticado):** ninguno — toda llamada requiere token válido.
- **Autenticación:** un **token por consumidor** (interno vs externo), **registrado** (se sabe quién lo posee/usó) y con **vigencia** (fecha de vencimiento); los tokens vencidos se rechazan. El **ciclo de vida del token** (crear, registrar consumidor, asignar vigencia, revocar, validar) lo **gestiona este microservicio** en una superficie admin propia (tabla de tokens), separada del API de consulta.
- **Acciones solo de admin:** ninguna de negocio en v1; la única superficie admin es la **gestión de tokens** (módulo de S3), restringida a red interna.

---

## 3. Funcionalidades por Módulo
*Comportamiento observable. P1 = MVP.*

### Módulo: Cálculo y transformación de deuda — Prioridad: P1
- El sistema recibe un `contract_id` y devuelve la deuda del contrato **transformada**, en **dos partes**:
  - **`totales`** (sumatoria de todas las notas): `total_monto_original · total_monto_factorizado · total_IGTF_original · total_IGTF_factorizado · tasa_del_día` (única para toda la consulta) · `tasa_factor` (sólo si todas las notas comparten el mismo factor) · `total_monto_en_bs · total_monto_en_bs_base`.
    - **El factor se resuelve POR NOTA** (cada nota, su primer `concept_motive_id` válido). Si las notas tienen factores distintos, `totales` omite `tasa_factor` y cada nota muestra el suyo en `detalles`.
  - **`detalles`** (una entrada por nota, con cálculos y desglose de conceptos): `id · monto_original · monto_factorizado · IGTF_original · IGTF_factorizado · aplica_factor · tasa_del_día · tasa_factor · monto_en_bs · monto_en_bs_base · start_date · end_date · concepts[]` (cada `concept` conserva los campos del origen y añade `monto_factorizado` por concepto cuando aplica el factor).
- **Reglas de cálculo:**
  - Factor = `tasa_aradial ÷ tasa_del_día` → 6 dec truncando.
  - Monto factorizado (nota y concepto) = `factor × amount` → 4 dec truncando (si no aplica, = original).
  - IGTF = `× 0.03` (sobre original y factorizado) → 4 dec.
  - monto_en_bs = `factorizado × tasa_del_día` → 4 dec; monto_en_bs_base = ¿aplica? `original × tasa_factor` : `original × tasa_del_día` → 4 dec.
  - Resolución del motivo: primer `concept_motive_id` válido (`null`/`""`→siguiente; todos `"0"`→no aplica); `aradial_services.recurrency="Si"` → aplica con `rate`, otro valor → no aplica.
  - Truncado por defecto / redondeo por **env var**; decimales (4/6) e IGTF (0.03) como **constantes / `enum`**.

**Contrato expuesto:**
- `GET /debt/{contract_id}` — header `Authorization: Bearer <token>`.
- `200 OK` → `{ "totales": {...}, "detalles": [...] }`.
- Errores uniformes `{ "error": { "code", "message" } }`: `401` token inválido/vencido · `403` origen no autorizado · `429` rate limit · `502/503` dependencia caída · `500` error inesperado.

- **Caso "Debt Not Exist":** la API externa responde 200 con `{message:"Debt Not Exist",status:"failure"}` → este servicio devuelve **200** con `detalles: []`, `totales` en cero y `"tiene_deuda": false`.

### Módulo: Gestión de tokens — Prioridad: P1
*(superficie admin, separada de `GET /debt`)*
- `POST /admin/tokens` (crear: consumidor + vigencia) · `GET /admin/tokens` (listar, sin secreto) · `DELETE /admin/tokens/{id}` (revocar) · `PATCH /admin/tokens/{id}` (vigencia/estado).
- Validación en cada `GET /debt/{contract_id}`: el token existe, no está expirado y no está revocado.
- Autorización de la superficie admin: **master credential en env + sólo red interna**; el consumidor externo nunca accede a `/admin` (sólo usa su token de consumo en `GET /debt`).

---

## 4. Flujos de Usuario
*Pasos exactos. Happy path + error path.*

### Flujo: Consultar deuda transformada (happy path)
1. El consumidor llama `GET /debt/{contract_id}` con `Authorization: Bearer <token>`.
2. El sistema **valida el token** (existe, no expirado, no revocado) y **el origen/uso** (rate limit).
3. El sistema consulta `getcontractdebt` (`contract_id`):
   - `200` + `"Debt Not Exist"` → responde `200 {detalles:[], totales:0, tiene_deuda:false}`.
   - `200` + arreglo de notas → continúa.
4. Obtiene la **tasa del día**: BD `exchange_rate_responses` (date=hoy, `id DESC`); si falla → API `getexchangerate`.
5. Por cada nota resuelve el **primer `concept_motive_id` válido** y consulta `aradial_services` (`recurrency="Si"` → aplica factor con `rate`).
6. Calcula por nota (factor, factorizado, IGTF, Bs, Bs base) con la política de decimales (truncado/redondeo).
7. Ensambla `{totales, detalles}` y responde `200`.

### Error paths por dependencia
- **`getcontractdebt` (dependencia dura):** 500 / timeout / caída → reintentar; si persiste → **502**.
- **BD tasa `exchange_rate_responses`:** si falla → fallback a API `getexchangerate`.
- **API `getexchangerate`** (tras caer la BD de tasa): si **ambas** fuentes fallan → **503** (sin Bs no se cumple el contrato).
- **`aradial_services` sin registro o `recurrency≠"Si"`** → **no aplica factor** (montos originales — correcto por regla).
- **`aradial_services` caída** (≠ sin registro) → **503** *fail-safe* (no se devuelven montos sin factorizar).
- **Timeouts** configurables (propuesta: `getcontractdebt` 3s · API tasa 2s · BDs 1s).
- **Reintentos:** 2 con backoff exponencial **sólo para transitorios** (timeout/5xx/conexión), nunca para 4xx.

---

## 5. Arquitectura
*(estructura técnica; decisiones grandes → ADR — ver `docs/adr/`)*

- **Plataforma:** microservicio backend (REST, síncrono).
- **Stack — Doble implementación (ADR-0001):** el mismo servicio en **Python** y en **Laravel (PHP)**, para probar en ambas plataformas. **El SPEC es el contrato canónico** que ambas deben satisfacer con comportamiento idéntico.
- **Frameworks + conformidad (ADR-0001):** Python → **FastAPI** (async/uvicorn, `decimal`); Laravel → **Laravel + Octane** (Swoole/RoadRunner, `bcmath`/`brick/math`). Entregable adicional: **suite de conformidad compartida** (casos dorados en JSON neutral, mismo input → mismo output exacto), con énfasis en casos límite de decimales; ambas implementaciones corren los mismos fixtures. **Riesgo #1: paridad decimal.**
- **Backend:** propio.
- **Almacenamiento:** sin BD de negocio propia en v1; sólo la **tabla de tokens** (superficie admin). Consume 2 BDs externas en sólo lectura.
- **Contrato expuesto:** `GET /debt/{contract_id}` (consumo) + `/admin/tokens` (admin, red interna).
- **Caché (ADR-0003) — Redis compartido:** tasa del día (TTL diario) · factor `aradial` por `concept_motive_id` (~5–15 min) · validación de token (~30s–1min, invalidar al revocar) · **`getcontractdebt` sin caché**. Redis aloja también los **contadores de rate-limit** (SC-4) y la **blacklist de tokens revocados**.

### APIs consumidas
| API | Base URL | Auth | Endpoints usados | Respuesta clave | Límites | Resiliencia |
|---|---|---|---|---|---|---|
| `getcontractdebt` | `{url}` (env) | sin auth (hueco configurable) | `GET /pi/getcontractdebt` body `{contract_id}` | arreglo `payment_note` o `{Debt Not Exist}` | por confirmar | timeout 3s · 2 reintentos · 502 si persiste |
| `getexchangerate` | `{url}` (env) | sin auth | `GET /api/getexchangerate` | `data.exchange` (id, name, rate, created_at) | por confirmar | fallback de la BD de tasa; 503 si ambas fallan |

### Bases de datos consumidas (sólo lectura)
| BD | Tabla | Campos usados | Resiliencia |
|---|---|---|---|
| MySQL #1 | `exchange_rate_responses` | `id, rate, date` (date=hoy, `id DESC`) | si falla → API `getexchangerate` |
| MySQL #2 | `aradial_services` | `concept_motive_id, recurrency, rate` | sin registro → no factor; caída → 503 fail-safe |

### ADRs
- **ADR-0001** Doble implementación (Python + Laravel) + suite de conformidad.
- **ADR-0002** Tokens auto-gestionados in-service.
- **ADR-0003** Caché con Redis (deuda sin caché).
- **ADR-0004** Fail-safe de dependencias (corrección > disponibilidad).

---

## 6. Requisitos No Funcionales

- **Concurrencia (v1):** diseño objetivo **~5.000 consultas simultáneas** (pico) con **escalado horizontal**; ajustable según pruebas de carga. (SC-2: p95 ≤ 400ms, media ideal <120ms.)
- **Datos sensibles y protección:** credenciales de BD, URLs y tokens en **variables de entorno**; **tokens de consumidor almacenados hasheados**; idealmente **secret manager** (Vault / AWS SM) si la infra lo permite. Nada de secretos en código ni en el repo.
- **Observabilidad:** logs estructurados; **traza de cada llamada externa** (latencia, status, error); métricas (p95, error-rate, cache hit/miss, 429s); **OpenTelemetry** si la infra lo soporta.
- **SLA:** best-effort **condicionado a la disponibilidad de `getcontractdebt`** (la deuda depende de esa API externa); la tasa se protege con fallback BD→API (SC-3).
- **Hosting / despliegue:** **contenedores Docker** con **orquestación (Kubernetes)** y escalado horizontal; proveedor cloud/on-prem según la infra del equipo.
- **Idiomas / i18n:** N/A para datos; **mensajes de error en español** + `code` estable para programar contra ellos.
- **Rate-limit / anti-abuso:** **por consumidor (token)**, límite configurable por `env` + techo global; excedido → `429` (SC-4). Contadores en Redis.
- **Auth de `getcontractdebt`:** actualmente **sin auth** (sólo `Accept`/`Content-Type`); prever **header de auth configurable por env** por si la API externa lo exige.
- **Offline / conectividad:** N/A — servicio online; las dependencias externas son obligatorias.
