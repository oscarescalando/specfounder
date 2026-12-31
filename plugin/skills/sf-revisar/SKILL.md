---
name: sf-revisar
description: Revisión por capas según el riesgo real del diff — clasifica con clasificar_riesgo.py y solo escala a sub-agentes de revisión (calidad, seguridad, refutador) cuando el nivel lo pide. Úsala tras implementar una tarea, una fase o antes de un release.
---

# sf-revisar — La revisión que paga el riesgo, no la costumbre

Revisar todo con todo es caro y no se sostiene. El nivel lo decide un script (0 tokens) sobre el diff; los sub-agentes de revisión solo entran cuando el nivel los llama.

## Pasos (en orden)
1. **Clasifica:** `git diff HEAD` (o el rango de la fase/release; los archivos nuevos sin commit solo salen tras `git add -N <archivo>`) → `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/clasificar_riesgo.py"`. Si da error no hay nivel: corrige lo que indica antes de seguir. El NIVEL manda:
   - **SIN_RIESGO** (solo docs, tests o imágenes) → relees tú el diff de un vistazo en el hilo. Sin sub-agentes. Fin.
   - **MEDIO** (código o configuración sin nada sensible) → sub-agente `sf-evaluador-calidad` con el diff + los criterios SC que cubren las tareas cambiadas + convenciones del proyecto.
   - **ALTO** (secretos, acceso, permisos, pagos o lo que declare el conf) → `sf-evaluador-calidad` y `sf-revisor-seguridad` **en paralelo**; el informe de seguridad entra al hilo completo, nunca resumido por terceros.
   - Si una tarea del alcance cita un control `CR-n` de un riesgo Crítico o Alto, trátalo como **ALTO** aunque el script diga menos: `RIESGOS.md` dice qué debe impedir.
2. **Refutación (solo ALTO):** sub-agente `sf-refutador` intenta romper el cambio; desarrolla máximo 3 escenarios de ataque con reproducción.
3. **Hallazgos:** cada uno con severidad (bloqueante / menor / nota), `archivo:línea` y fix concreto. Los bloqueantes se corrigen **antes** de marcar la tarea hecha o cerrar la fase; los menores, en la misma tarea o se anotan en el journal.
4. **Registro:** journal NOTA con los hallazgos estructurales (patrones que se repetirán en próximas tareas — candidatos a regla vía `sf-crear-regla`).

## Salida
Veredicto en una línea: `nivel <X> · <n> hallazgos (<b> bloqueantes) · PASS/FAIL`. Detalle completo solo si hubo hallazgos.

## Paradas
- Hallazgo bloqueante en seguridad → NO se cierra la fase: se corrige y se re-clasifica.
- El refutador demuestra un fallo que invalida la prueba SC de una tarea hecha → la tarea vuelve a pendiente (revertir `[x]` en TASKS.md).
- Código crítico para este proyecto que salió MEDIO → revísalo como ALTO y propone añadir la regla a `.specfounder/rutas-sensibles.conf`: se suma a las del kit y reinstalar no la toca. Es código: va en un commit (con `git add -f` si el repo ignora `.specfounder/`).
- Salió ALTO por una palabra que aquí no es sensible (`session` en una app de terapias) → esta vez revísalo como ALTO y propone la misma regla con MEDIO en ese archivo. No la bajes sin que el usuario lo apruebe.
