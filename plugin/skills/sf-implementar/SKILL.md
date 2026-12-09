---
name: sf-implementar
description: Ejecuta TASKS.md tarea a tarea con delegación al sub-agente sf-implementador: gate G7 primero, paquete con tareas.py, verificación contra el SC y `hecha` + commit por tarea. Úsala cuando spec y tareas ya existen y toca construir en el proyecto destino.
---

# sf-implementar — Del TASKS.md al código, una tarea por vuelta

El hilo principal **no implementa**: arma paquetes pequeños, delega en el sub-agente `sf-implementador` y verifica. Cada vuelta = una tarea TG-n = un commit. Nunca leas el código base entero en el hilo para una tarea.

## Pasos (en orden)
1. **Gate G7 (solo la primera vuelta de la sesión):** `python3 .claude/specfounder/scripts/validar_preparacion.py`. FAIL → paras y lo dices: el spec o el TASKS tienen trazabilidad rota (arreglar con sf-plan / re-spec), no se implementa encima.
2. **Capacidad (solo la primera vuelta, si no existe `CAPACIDAD.md`):** `sf-capacidad` — sin saber cómo se verifica aquí, no se delega nada.
3. **Paquete:** `python3 .claude/specfounder/scripts/tareas.py siguiente` (o `siguiente TG-n` si la persona pide una concreta). Devuelve fase + tarea + `cubre` + `prueba`.
4. **Delegación acotada:** lanza el sub-agente `sf-implementador` con: el paquete, el fragmento del SPEC que cubre (solo la sección alcanzada por `cubre`), los ADRs que restringen y 2-3 rutas de arranque. Nada más.
5. **Verificación:** al volver el informe, comprueba la prueba declarada (corre el test/comando de CAPACIDAD.md o evalúa el criterio SC). Si falla y la causa no es obvia → sub-agente `sf-depurador` (diagnostica, no edita) y aplica el fix propuesto en el hilo.
6. **Cierre de tarea:** `tareas.py hecha TG-n` + commit de la tarea (Conventional Commits, sin atribución de IA — la barrera del instalador lo guarda).
7. Repite desde el paso 3. Si la tarea marcada completa la fase → corte por fase (`sf-checkpoint` + journal CORTE).

## Salida
Por vuelta, una línea para la persona: `TG-n hecha — <qué cambió> — <cómo se verificó>`. El detalle vive en el informe del sub-agente y en el commit.

## Paradas
- G7 en rojo, o la tarea no traza a nada del SPEC.
- La prueba declarada es imposible de verificar tal cual (falta infraestructura de tests) → proponer cómo verificarla antes de implementar.
- Más de 2 ciclos depurador sin causa raíz → volver a la persona con el diagnóstico.
- El implementador reporta que el código existente contradice el SPEC → para y propón re-spec; nunca "arregles" el spec desde el código.
