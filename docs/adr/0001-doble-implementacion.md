# ADR-0001 — Doble implementación (Python + Laravel)

- **Estado:** Aceptado
- **Fecha:** 2026-07-09
- **Sección:** S5 Arquitectura

## Contexto
El equipo domina **Python** y **Laravel (PHP)**. Se quiere poder probar el servicio en ambas plataformas para comparar rendimiento y comportamiento.

## Decisión
Implementar el **mismo microservicio dos veces** (Python/FastAPI y Laravel+Octane). El **SPEC neutral es el contrato canónico** que ambas deben satisfacer con **comportamiento idéntico**, validado por una **suite de conformidad compartida** (casos dorados en JSON neutral), con énfasis en paridad decimal.

## Consecuencias
- **+:** validación multiplataforma; mitiga el riesgo de atarse a un solo stack; aprovecha el conocimiento del equipo.
- **−:** 2× esfuerzo de mantenimiento; la paridad (especialmente decimal) exige disciplina y la suite de conformidad como entregable permanente.
- **Reversibilidad:** baja — desmantelar una implementación ya construida y en producción es costoso.
