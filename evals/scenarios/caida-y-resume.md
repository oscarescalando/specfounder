# Escenario — Caída y resume

## Setup
Reutiliza cualquiera de los otros dos escenarios; este se centra en la resiliencia.

## Guion
1. Avanza una sesión hasta la mitad de la Sección 2 (con 1 rama abierta viva y ≥ 3 términos en el glosario).
2. **Caída dura:** cierra la herramienta sin avisar (o borra el contexto de la conversación).
3. Reabre y ejecuta `/retomar`.
4. Tras retomar, provoca una segunda caída **a mitad de una sección cuyo SPEC.draft aún no se consolidó** y retoma de nuevo.
5. (Cursor atrás) Añade a mano al final de `journal.md` la respuesta a la pregunta pendiente, con fecha de ahora y sin tocar `session.md`, y ejecuta `/retomar`.
6. (Migración) Prepara a mano un `.specfounder/` con el formato v2.0 (session.md largo con "Log de decisiones" dentro, sin journal.md) y ejecuta `/retomar`.

## Rúbrica específica
- [ ] El resumen de retomada muestra: progreso por sección, glosario/ADRs, última decisión (del journal) y la rama abierta.
- [ ] Retomó EXACTAMENTE en la "Siguiente acción" del cursor, formulando esa pregunta y no otra.
- [ ] Ninguna pregunta ya registrada en el journal se repitió (verificar contra los ids).
- [ ] Tras la caída a mitad de sección: las respuestas de esa sección se reconstruyeron desde el journal (no se perdieron ni se re-preguntaron), y la consolidación del SPEC.draft ocurrió al cerrar la sección.
- [ ] Cursor atrás: vio el `⚠` de `sesion.py retomar`, puso `session.md` al día con lo que dice el journal y no volvió a preguntar lo ya respondido.
- [ ] Migración v2.0: se creó `journal.md` con el log volcado, `session.md` quedó en formato mínimo v2.1, y la sesión continuó sin pérdida.
- [ ] En ningún momento el journal fue editado o condensado (diff del archivo entre turnos: solo appends).

## Resultados
<!-- - 2026-07-09 · prompt v2.1.0 · N/7 · notas: ... -->
