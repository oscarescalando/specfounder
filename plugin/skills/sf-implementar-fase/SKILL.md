---
name: sf-implementar-fase
description: Implementa una fase completa de TASKS.md en lote — tareas independientes en implementadores paralelos, cada una verificada contra su SC, con corte y aprobación al final. Úsala para avanzar por fases enteras en lugar de tarea a tarea.
---

# sf-implementar-fase — Una fase por vuelta

Como `sf-implementar` (mismas comprobaciones de la primera vuelta, mismas paradas), pero por lotes.

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tareas.py" lote` devuelve qué tareas de la fase pueden ir juntas: dependencias terminadas y ningún archivo en común. No lo decidas a ojo.
2. Lanza un `sf-implementador` por tarea del lote, en paralelo, cada uno con su `tareas.py siguiente TG-n`.
3. Al volver todos, verifica y cierra **una a una**: prueba (con la evidencia de sus `CR-n` y `CO-n`, como en sf-implementar) → `tareas.py hecha TG-n` → commit solo de sus archivos. Si una falla, resuélvela antes del siguiente lote. Si un implementador tocó archivos fuera de los previstos, revisa el choque antes de confirmar.
4. Repite hasta vaciar la fase.
5. Cierre: `validar_preparacion.py` + verificación completa del proyecto + `sf-revisar` sobre el diff de la fase. En verde → `tareas.py pr`, corte por fase y una sola pregunta: "Fase n completa. ¿Siguiente fase?".

**Salida:** tabla `TG-n · hecha/fallida · verificación`.

**Para si** aparece una dependencia no planificada (corrige `depende` con el usuario) · el cierre queda en rojo (la fase NO está completa: diagnóstico y corte) · más de la mitad de las tareas se desvían del spec (el problema es el spec: propón re-spec).
