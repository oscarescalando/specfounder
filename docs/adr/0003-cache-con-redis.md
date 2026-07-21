# ADR-0003 — Caché con Redis

- **Estado:** Aceptado
- **Fecha:** 2026-07-09
- **Sección:** S5 Arquitectura

## Contexto
Miles de consultas simultáneas; la tasa del día cambia 1×/día y el catálogo `aradial_services` casi no cambia. Sin caché, cada consulta impacta BDs y APIs externas.

## Decisión
Usar **Redis compartido** (compatible con ambas implementaciones): cachear **tasa del día** (TTL diario), **factor `aradial`** por `concept_motive_id` (TTL ~5–15 min) y **validación de token** (~30s–1min, invalidada al revocar). **No cachear `getcontractdebt`** (la deuda es en tiempo real). Redis aloja también los **contadores de rate-limit** y la **blacklist de tokens revocados**.

## Consecuencias
- **+:** reduce drásticamente la presión sobre las fuentes; soporta la concurrencia objetivo; unifica caché, rate-limit y blacklist.
- **−:** introduce un componente adicional (Redis) y el riesgo de **datos levemente desfasados** (tasa/factor) dentro del TTL; requiere invalidación cuidadosa de tokens.
- **Reversibilidad:** baja — quitar Redis implica rediseñar rate-limit y la blacklist además del caché.
