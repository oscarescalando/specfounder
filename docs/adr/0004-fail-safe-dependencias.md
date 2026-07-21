# ADR-0004 — Fail-safe de dependencias (corrección > disponibilidad)

- **Estado:** Aceptado
- **Fecha:** 2026-07-09
- **Sección:** S4/S5 Resiliencia

## Contexto
El servicio orquesta varias fuentes (API de deuda, BD/API de tasa, BD de factor). Ante fallos hay que decidir entre degradar (devolver algo) o fallar (no devolver nada incorrecto). Es un servicio **financiero**: devolver montos equivocados es peor que no responder.

## Decisión
Política **fail-safe** orientada a la corrección:
- `getcontractdebt` cae → **502** (no hay deuda fuente).
- Tasa: BD → fallback API; si **ambas** fallan → **503** (sin Bs no se cumple el contrato).
- `aradial_services` **sin registro** o `recurrency≠"Si"` → **no aplica factor** (montos originales, correcto por regla).
- `aradial_services` **caída** → **503** (**no** se devuelven montos sin factorizar).
- Timeouts configurables + 2 reintentos con backoff sólo para transitorios.

## Consecuencias
- **+:** nunca se devuelven montos incorrectos por degradación silenciosa; comportamiento predecible para el consumidor.
- **−:** se sacrifica algo de disponibilidad ante caídas de dependencias (preferimos no responder a responder mal).
- **Reversibilidad:** baja — cambiar a degradación tolerante cambiaría la semántica financiera del contrato.
