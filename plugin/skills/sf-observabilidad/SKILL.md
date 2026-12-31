---
name: sf-observabilidad
description: Observabilidad opcional con OpenTelemetry sobre un spec ya emitido — qué flujos seguir, con qué pasos y cómo probarlo, en cualquier lenguaje. Úsala cuando el usuario acepta aplicarla tras emitir, o la pide para un flujo.
---

# sf-observabilidad — Seguir lo importante sin frenarlo

Escribe un contrato, `OBSERVABILIDAD.md`, igual para todos los lenguajes: qué se sigue, con qué nombres y qué pruebas lo demuestran. Script: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/observabilidad.py"` (en un módulo, añade su carpeta como RUTA).

## Pasos (en orden)
1. **Alcance.** Sin spec emitido, para. Funcionalidad nueva: solo sus flujos. Guarda `observabilidad: si` (sf-checkpoint). El archivo va junto al `session.md` de ese alcance, desde `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/observabilidad.template.md`.
2. **Qué se sigue.** Propón solo los flujos que mueven dinero, cambian un estado importante, cruzan a otro sistema o siguen en segundo plano. Los demás: `sin observar: motivo`. Si hay `RIESGOS.md`, cada control `operacion` pide una alerta con `cubre: CR-n`. El usuario confirma la lista en un turno.
3. **Contrato de cada flujo.** De 3 a 8 pasos con nombre fijo (`cobro.autorizar`), marcando `(externo)` si espera a otro sistema y `(después)` si ocurre más tarde, en otra traza enlazada con la primera. Datos: el identificador interno de la operación y poco más, nunca personales ni secretos. Una métrica de duración, que da cantidad, errores y tiempo de trabajo; la espera entre trazas no cuenta.
4. **Entornos.** Uno por lenguaje que ejecuta esos flujos (Sección 5 del spec o el código). Consulta la documentación oficial vigente, no tu memoria: versión, estado de trazas y métricas, y cómo se arranca. Si algo no es estable, dilo antes de que el usuario apruebe. Lee antes [references/arranque.md](references/arranque.md).
5. **Controles.** Los que trae la plantilla. `apagada`, `destino` e `impacto` se definen una vez y se prueban en cada entorno; un módulo posterior los hereda con `Base:`. `pasos` y `error` van por flujo: súmalos si comparten prueba.
6. **Aprobación.** Antes, `observabilidad.py validar --borrador` en PASS. Sola en su turno: qué se sigue, qué no y qué no es estable. Después `Aprobada: Nombre, AAAA-MM-DD`, `observabilidad.py validar` y línea NOTA en el journal.
7. **Sigue** con `sf-plan`: el arranque es una tarea temprana y cada `CO-n` queda en alguna tarea.

## Al construir
- Cada control probado: `observabilidad.py verificar CO-n --comando "<cmd>" --resultado "<salida real>"`. En `impacto`, la medida con y sin observabilidad.
- Al terminar: `observabilidad.py cerrar`. Busca además envíos inmediatos en el código.

## Salida
`OBSERVABILIDAD · <n> flujos seguidos · <n> controles · aprobada por <nombre>`

## Paradas
- El usuario no quiere seguir: `observabilidad: "no"` y continúa con el plan.
- Ningún flujo lo merece: deja los motivos y recomienda "no".
- Un impacto por encima del presupuesto no se cierra: menos pasos o menos muestreo, y se vuelve a medir.
- No sustituye a la auditoría: lo que deba conservarse como prueba va en los datos del negocio.
