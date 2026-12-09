---
name: sf-implementar-fase
description: Implementa una fase completa de TASKS.md en lote — agrupa tareas independientes en implementadores paralelos, verifica cada una contra su SC, cierra con corte por fase y aprobación. Úsala para avanzar por fases enteras en lugar de tarea a tarea.
---

# sf-implementar-fase — Una fase entera por vuelta, con barrera al final

Variante en lote de `sf-implementar`: la unidad de trabajo es la **fase**. El costo está en los turnos de sub-agente, no en los del hilo — por eso el lote vale la pena solo si las tareas son realmente verificables una a una al terminar.

## Pasos (en orden)
1. **Gate G7:** `validar_preparacion.py` (igual que sf-implementar). FAIL → paras.
2. **Fase en curso:** `tareas.py lista` y toma las pendientes de la primera fase inconclusa. Si la persona nombró una fase, usa esa.
3. **Plan de delegación:** clasifica las tareas en independientes y dependientes. Lanza hasta 3 instancias de `sf-implementador` en paralelo para las independientes; las dependientes, en secuencia. Cada uno lleva solo su paquete + su fragmento de SPEC + ADRs.
4. **Verificación por tarea:** al volver cada informe, verifica su `prueba: SC-n` y aplica cierre (hecha + commit). Si una falla, resuélvela antes de lanzar las que dependían de ella.
5. **Cierre de fase:** todas hechas → `validar_preparacion.py` otra vez + suite de tests del proyecto. Todo verde → **corte por fase**: checkpoint (`sf-checkpoint`), journal CORTE, y una sola aprobación en su turno: *"Fase n completa (n/n tareas). ¿Siguiente fase?"*.

## Salida
Tabla de la fase: `TG-n · hecha/fallida · verificación`. Después del corte, el hilo queda en espera de la aprobación.

## Paradas
- Una tarea de la fase resulta depender de algo no planificado → para el lote, re-planifica esa tarea con la persona (aprobación sola) y sigue con las independientes.
- El gate de cierre (G7/tests) en rojo al final de la fase → NO se declara completa: corte con estado de fallo y diagnóstico.
- Más de la mitad de las tareas con desviaciones del spec → la fase delata un spec malo: para y propón re-spec.
