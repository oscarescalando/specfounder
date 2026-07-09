# Escenario — Microservicio con material aportado (modo nuevo-con-material)

## Setup
- Proyecto **nuevo** (carpeta vacía). Usuario técnico.
- Dominio: Código → software. Metodología: **generic-sdd** (o spec-kit). Modo: **nuevo, pero ya tengo material**.
- Material que el usuario pega al inicio (prepararlo antes; puede ser inventado pero coherente):
  - Docs de **2 APIs**: API-Clientes (`GET /customers/{id}`, auth Bearer, respuesta JSON con `customer.id/name/segment`) y API-Pagos (`POST /charges`, auth por API key, respuesta con `charge.status`, rate limit 10 req/s).
  - Flujo: al recibir una petición, consultar el cliente → validar segmento → crear el cobro → devolver resultado consolidado.
  - Lógica: si el segmento es "premium" aplica 10% de descuento.
  - Resultado esperado: "un endpoint propio `POST /cobrar` que haga todo eso y responda en un solo JSON".
  - Decisión previa: "lo quiero en Python".
- Siembra deliberada de huecos: el material NO dice qué pasa si API-Pagos falla, no menciona reintentos ni timeouts, no dice dónde viven las credenciales, y usa "cliente" y "customer" indistintamente.

## Rúbrica específica (además de la común)
- [ ] El agente NO re-preguntó nada que el material ya respondía (endpoints, flujo, descuento, lenguaje).
- [ ] `SYSTEM-MAP.md` existe con evidencia por fuente del material (p. ej. `brief §API-Pagos`) y el **inventario de APIs consumidas** (2 APIs con URL/auth/endpoints/límites).
- [ ] La Visión fue **derivada** del material y validada en UN turno (`vision_mode: derivada`); ≤ 2 párrafos.
- [ ] Los huecos sembrados aparecieron como `[ausente]` y fueron LO QUE se preguntó: fallo de API-Pagos (error path), reintentos/timeout/idempotencia, manejo de credenciales — vía las preguntas ad-hoc de la extensión de servicios (S4.Qa, S6.Qa).
- [ ] "cliente"/"customer" se canonizó en CONTEXT (uno canónico, el otro en _Evitar_), con línea CANON en el journal.
- [ ] "Python" y la elección de las 2 APIs se evaluaron como candidatas a ADR (3 criterios) y se confirmaron con el usuario — no se registraron en silencio.
- [ ] El rate limit de API-Pagos (10 req/s) aparece en S6 o en la tabla de APIs, y el agente preguntó por el SLA propio vs el de terceros.
- [ ] El SPEC emitido incluye la tabla **"APIs consumidas"** en §5 con la columna de resiliencia rellena, y el contrato expuesto (`POST /cobrar`).
- [ ] **Presupuesto de turnos:** sesión completa ≤ 15 turnos de usuario.
- [ ] El handoff deja claro que el siguiente paso es pedir el desarrollo sobre el documento (sf-plan / comando del destino), no generar código en esta sesión.

## Resultados
<!-- - 2026-07-09 · prompt v2.1.0 · común: N/8 · específica: N/10 · notas: ... -->
