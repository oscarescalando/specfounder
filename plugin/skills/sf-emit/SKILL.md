---
name: sf-emit
description: Emite los artefactos finales del spec en la metodología elegida (OpenSpec, GitHub Spec-Kit, SDD genérico o Biblia creativa) con el formato literal del destino, los valida y genera el handoff. Úsala al cierre, tras la pasada de sf-verify.
---

# sf-emit — Compilar el spec al destino

**No emitas si** falta alguna sección (salvo glosario-urgente), hay ramas abiertas, `validar_spec.py` falla o sf-verify dejó bloqueantes. Di qué falta.

1. **SDD genérico:** es una copia, no lances sub-agente. En modo programa, `programa.py emitir <id>`; si no, copia los archivos según `${CLAUDE_PLUGIN_ROOT}/specfounder/methodologies/generic-sdd.md`. **Las demás:** lanza el sub-agente `sf-emitter` (proceso en `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/emitter.md`; sin sub-agentes, síguelo en el hilo). Es transcripción a un formato fijo: no necesita el modelo fuerte. En modo programa, primero el alcance «común» y después uno por módulo cerrado, hasta 3 en paralelo.
2. A su vuelta, valida con `sf-validate` nivel 2. Si el emisor reporta un hueco en el spec, resuélvelo con el usuario; no se rellena inventando.
3. `phase: emitido` (en modo programa ya está puesta: `emitir` la exige) y línea `EMIT` con las rutas (sf-checkpoint).
4. Entrega el handoff y ofrece lo siguiente: `sf-plan` (plan y tareas) y `sf-html` (documentación para personas).
