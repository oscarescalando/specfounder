---
name: sf-documentar
description: Actualiza la documentación del proyecto destino tras una fase o un release — delega en el sub-agente sf-documentador (haiku, turnos acotados) para proponer parches mínimos. Úsala al cerrar fase o release, no por cada tarea.
---

# sf-documentar — Docs al día sin reescribir lo que no cambió

La documentación que se actualiza por tarea muere de ruido; la que se actualiza por fase/release se sostiene. El sub-agente `sf-documentador` propone parches mínimos; el hilo los aplica y valida.

## Pasos (en orden)
1. **Alcance:** qué cambió desde el último corte — rango de commits (`git log <último-tag-o-corte>..HEAD --oneline`) o las tareas hechas de la fase. Nada fuera de ese alcance.
2. **Delegación:** lanza `sf-documentador` con el alcance (diffs o lista de tareas), la lista de archivos de docs existentes (README, `docs/`) y máximo 2 instrucciones de foco si el cambio tiene un tema (p. ej. "nuevo endpoint de exportación").
3. **Aplicación:** el hilo aplica los parches propuestos que va a aceptar. Antes de aplicar cada uno, valida la regla: **ninguna frase nueva puede afirmar comportamiento que no salga del diff o del código** — lo marcado `?? verificar` se resuelve en el hilo o se descarta.
4. **Cierre:** journal NOTA con los archivos tocados (uno por línea, `doc: <archivo> — <una línea>`).

## Salida
Lista: `<archivo> — <qué cambió, en una línea>`. Sin volcar los parches al chat.

## Paradas
- Los cambios del alcance no tocan nada documentado (código interno sin superficie) → lo dices y no tocas docs: "sin impacto en documentación".
- Más de la mitad de los parches propuestos marcan `?? verificar` → el alcance fue demasiado grande para un solo documentador: divide por temas y relanza.
