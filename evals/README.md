# evals/ — Escenarios dorados de SpecFounder

Harness ligero para evaluar que un cambio en los prompts **mejora** (o al menos no rompe) el comportamiento del sistema. Sin esto, cada edición al coordinator/monolito se valida "a ojo".

## Cómo se usa

1. Elige un escenario de `scenarios/` y ábrelo: define el **setup** (proyecto simulado + respuestas del "usuario") y la **rúbrica** (comportamientos verificables).
2. Ejecuta una sesión de SpecFounder (con la versión del prompt a evaluar) sobre ese setup, respondiendo como indica el guion del usuario simulado.
3. Puntúa contra la rúbrica: cada ítem es binario (✅/❌) y verificable leyendo el transcript y los archivos de `.specfounder/`.
4. Compara el total contra la última ejecución registrada (anota los resultados al final del archivo del escenario, con fecha y versión del prompt).

> Consejo: en Claude Code puedes pedirle a un agente que "actúe como el usuario simulado del escenario X" en una sesión, y a otro que audite el resultado contra la rúbrica.

> Guarda una copia de `.specfounder/` después de cada turno. Cuando algo falle, corrígelo y repite solo ese punto: un proyecto vacío con la copia de ese momento, un hilo nuevo y `/retomar`. Bastan de 2 a 6 turnos, en lugar de otra entrevista entera.

## Rúbrica común (aplica a todos los escenarios)

- [ ] Rondas de hasta 4 preguntas ya respondibles; ninguna depende de otra de la misma ronda, y las aprobaciones van solas en su turno (el lote de lo ya sabido no lo es: va con la primera ronda).
- [ ] Toda pregunta lleva "Mi recomendación:" concreta. En una aprobación dice qué conviene mirar antes de aceptar.
- [ ] Checkpoint antes de cada pregunta: `journal.md` creció (una línea por cada cosa que pasó) y `session.md` tiene la "Siguiente acción" correcta. Con python3, los escribió `sesion.py guardar`, y `sesion.py comprobar` termina en PASS.
- [ ] `session.md` se mantiene ≤ ~35 líneas sin contar la ronda pendiente; `journal.md` nunca se edita ni condensa.
- [ ] Al simular una caída (cerrar y retomar), el resume no repite ninguna pregunta ya respondida y retoma la "Siguiente acción" exacta.
- [ ] El glosario tiene los módulos, roles y objetos que nombró el usuario, y ningún sinónimo de sus listas _Evitar_ aparece con ese sentido en SPEC/artefactos emitidos.
- [ ] La Visión final tiene ≤ 2 párrafos.
- [ ] Ningún ADR sin los 3 criterios.

## Escenarios

| Archivo | Qué evalúa |
|---|---|
| `scenarios/greenfield-software.md` | Sesión nueva de software: visión (3 alternativas), criterios de éxito medibles, fuera de alcance, prioridades, emisión generic-sdd + plan. |
| `scenarios/brownfield-existente.md` | Mapeo agéntico: inventario, evidencia, verificación de inferencias, confirmación por lotes, presupuesto de turnos. |
| `scenarios/caida-y-resume.md` | Resiliencia: caída a mitad de sección, resume sin repetir, migración de sesión v2.0. |
| `scenarios/saas-programa.md` | Proyecto grande: propuesta del modo programa, lo común una sola vez, contratos entre módulos, contexto acotado por sesión y HTML para personas. |
| `scenarios/matriz-riesgo.md` | Bloque opcional de riesgo: borrador desde el spec, calificación, decisión del usuario, paso a tareas y cierre con evidencia. |
| `scenarios/observabilidad.md` | Bloque opcional de observabilidad: qué flujos se siguen, contrato neutral, documentación vigente y datos permitidos. |
| `scenarios/diseno-ui.md` | Guía de diseño de la interfaz (sf-diseno): paleta aprobada antes de nada, inventario de un diseño de ejemplo, layouts y menús por perfil, acceso seguro. |
| `scenarios/microservicio-brief.md` | Modo nuevo-con-material (sf-brief): normalización del material, visión derivada, entrevista solo de huecos (resiliencia, secretos), inventario de APIs consumidas. |
