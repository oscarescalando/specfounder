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
- [ ] Tras la caída a mitad de sección: las respuestas de esa sección se reconstruyeron desde el journal (no se perdieron ni se re-preguntaron), y la sección quedó escrita en el SPEC.draft antes de darla por completa.
- [ ] Cursor atrás: vio el `⚠` de `sesion.py retomar`, puso `session.md` al día con lo que dice el journal, enseñó el resumen ya corregido y no volvió a preguntar lo ya respondido.
- [ ] Migración v2.0: al guardar la primera respuesta se creó `journal.md` con el log volcado, `session.md` quedó en formato mínimo v2.1, y la sesión continuó sin pérdida.
- [ ] En ningún momento el journal fue editado o condensado (diff del archivo entre turnos: solo appends).

## Resultados
<!-- - AAAA-MM-DD · prompt vX.Y.Z · común: N/8 · específica: N/7 · notas: ... -->
Las dos entrevistas usaron el prompt portable, instalado como para OpenCode pero sin abrir OpenCode, con un modelo ligero (haiku) y tres cortes; cada corte lo retomó un agente sin memoria de la conversación. La migración se probó aparte. Cuentan como ❌ los ítems que fallan una sola vez.

- 2026-12-31 · prompt v2.9.0, con los comandos ya corregidos (antes el prompt se leía cortado y la sesión se guardaba a mano) · común: 5/8 · específica: 4/7 · notas: 20 turnos hasta emitir. Ningún corte perdió respuestas ni repitió preguntas. Falló: dos secciones se dieron por cerradas sin escribirlas, así que el usuario aprobó un borrador que después se rehízo para pasar G1; no hubo glosario; un resumen de tres no lo decía; la sesión v2.0 no pasó su log a `journal.md`; la aprobación de la solicitud llevaba al lado otras dos preguntas y ninguna recomendación.
- 2026-12-31 · v2.9.0 con las correcciones de la versión siguiente · común: 5/8 · específica: 4/7 · notas: 28 turnos hasta el plan; `SPEC.md` y `CONTEXT.md` idénticos a los borradores aprobados y migración v2.0 completa. Las notas no suben porque salieron fallos nuevos: la sección 3 se cerró con «Pendiente» en sus seis módulos y por eso se repitió una pregunta; el resumen del tercer corte no enseñó las ramas abiertas; la aprobación de la solicitud llevaba al lado la pregunta del nombre, con una recomendación vacía; la revisión final no llevaba ninguna; el spec usa un sinónimo que su glosario manda evitar.
- **Repasos cortos de esos fallos, ya corregidos** (2 a 6 turnos cada uno): bien la sección 3, que recogió lo decidido antes del corte; el resumen con sus ramas abiertas; y las dos aprobaciones, solas y con recomendación. Los sinónimos siguen dependiendo del verificador. Falta una entrevista entera con el texto definitivo.
