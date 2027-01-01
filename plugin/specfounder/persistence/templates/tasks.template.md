# TASKS — <proyecto o módulo>

<!-- Una línea por tarea. Obligatorios: `cubre` (el módulo o el flujo del SPEC, `S3.X`; las demás
     secciones se pueden citar enteras, `S5`) y `prueba` (criterio SC-n; también controles CR-n
     o CO-n si se aplicó riesgo u observabilidad: `prueba: SC-1, CR-2`).
     Opcionales: `depende` (orden) y `archivos` (sin ellos, la tarea no se ejecuta en paralelo).
     Comprobar con: validar_preparacion.py (puerta G7) -->

## Fase 1 — <nombre> (P1)

- [ ] TG-1 · <tarea concreta y verificable> · cubre S3.Módulo-X · prueba: SC-1 · archivos: src/x
- [ ] TG-2 · <tarea> · cubre S4.Flujo-Y · prueba: SC-2 · depende: TG-1 · archivos: src/y
