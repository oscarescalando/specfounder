---
name: sf-retro
description: Retrospectiva del ciclo en 3 preguntas — qué el spec no vio, qué se hizo dos veces y qué regla nueva emerge; deja el aprendizaje en el journal y propón regla o re-spec. Úsala al cerrar una fase grande, un release o el proyecto.
---

# sf-retro — Aprender del ciclo en una vuelta, sin ceremonia

La retro que no produce un cambio concreto (regla, enmienda de spec, ADR) es tokens tirados. Tres preguntas, respuestas cortas, una consecuencia por cada "sí".

## Pasos (en orden)
1. **Insumos (lee solo esto):** journal de la fase/release (NOTA y CORTE), ADRs nuevos, hallazgos estructurales de `sf-revisar`, tareas re-planificadas a mitad de camino. No releas el SPEC ni el código.
2. **Las 3 preguntas** — respóndelas tú en el hilo, una línea por respuesta:
   - ¿Qué el SPEC debió decir y no dijo? (costo: re-planificación, sorpresa en implementación)
   - ¿Qué se hizo dos veces o se deshizo?
   - ¿Qué regla nueva aplicaría el equipo mañana sin que se la expliquen?
3. **Consecuencias, máximo una por pregunta:**
   - Pregunta 1 con respuesta sustantiva → propone **re-spec acotado** (enmendar la sección afectada, no reescribir el spec).
   - Pregunta 2 → ¿es falta de plan o falta de convención? Convención → `sf-crear-regla`.
   - Pregunta 3 con sí claro → propone crear la regla (`sf-crear-regla`) — con el texto borrador de la regla ya escrito.
4. **Registro:** journal NOTA con las conclusiones (máximo 5 líneas, cada una accionable). Las propuestas de regla/re-spec esperan aprobación de la persona — sola en su turno.

## Salida
3 respuestas + máximo 3 propuestas concretas (regla / re-spec / nada). Si las tres preguntas salen vacías, lo dices y cierres: retro sin hallazgos también es un resultado válido.

## Paradas
- No hay journal ni rango de cambios que retroalimentar (cambio único y chico) → la retro no aplica: dilo y no la fuerces.
