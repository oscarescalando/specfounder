---
name: sf-implementar
description: Ejecuta TASKS.md tarea a tarea delegando en el sub-agente sf-implementador, con gate G7, verificación contra el SC y un commit por tarea. Úsala cuando ya hay spec y tareas, o un plan corto, y toca construir en el proyecto destino.
---

# sf-implementar — Una tarea, una vuelta, un commit

El hilo no implementa: prepara, delega y verifica. Scripts en `${CLAUDE_PLUGIN_ROOT}/scripts/`; en modo programa añade la carpeta del módulo como RUTA.

**Primera vuelta de la sesión**
- `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validar_preparacion.py"` (gate G7). FAIL → para: se arregla con sf-plan o re-spec.
- Sin `.specfounder/CAPACIDAD.md` → `sf-capacidad`: hay que saber cómo se verifica aquí.

**Cada vuelta**
1. `tareas.py siguiente [TG-n]` da el paquete, con el fragmento del SPEC ya incluido. No abras el SPEC.
2. Lanza `sf-implementador` con el paquete, los ADRs que restringen, el glosario que aplique y 2-3 rutas de arranque. Nada más.
3. Comprueba tú la prueba declarada con el comando de CAPACIDAD.md. Si cita un `CR-n` o `CO-n`, anota su evidencia: `riesgos.py` (CR) u `observabilidad.py` (CO) `verificar <id> --comando "<cmd>" --resultado "<salida real>"`. Si falla y la causa no es obvia → `sf-depurador` diagnostica y tú aplicas el fix.
4. `tareas.py hecha TG-n` y commit con el mensaje de `tareas.py commit TG-n` (`--tipo fix` si procede).
5. ¿Última de la fase? `sf-revisar`, texto del PR con `tareas.py pr`, y corte por fase. ¿Última de todas y hay matriz de riesgo u observabilidad? `riesgos.py cerrar` y `observabilidad.py cerrar`; en FAIL, el trabajo no está terminado.

**Plan corto** (`docs/planes/<slug>/plan.md`): la misma vuelta, sin SPEC ni TG-n. El gate es `validar_preparacion.py docs/planes/<slug>`; el paquete, el paso que da `plan.py siguiente docs/planes/<slug>`; la prueba, lo que dice el propio paso. Verificado, márcalo `[x]` en el plan y haz el commit.

**Salida por vuelta:** `TG-n hecha — <qué cambió> — <cómo se verificó>`.

**Para y pregunta si** la prueba no se puede verificar tal cual · 2 ciclos de depurador sin causa raíz · el código existente contradice el SPEC (propón re-spec; no ajustes el spec al código). `git push`, abrir PR o publicar issues, solo si el usuario lo pide.
