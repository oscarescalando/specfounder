---
name: sf-emit
description: Emite los artefactos finales del spec en la metodología elegida (OpenSpec, GitHub Spec-Kit, SDD genérico o Biblia creativa) con el formato literal del destino, los valida y genera el handoff. Úsala al cierre, tras la pasada de sf-verify.
---

# sf-emit — Compilar el spec al destino

**No emitas si** falta alguna sección (salvo glosario-urgente), hay ramas abiertas, `validar_spec.py` falla, sf-verify dejó bloqueantes o el usuario no ha aprobado este borrador. Di qué falta. Si lo ha aprobado, emite en ese mismo turno: no pidas otro permiso.

1. **SDD genérico:** es una copia literal del borrador aprobado (`cp`), sin sub-agente y sin reescribir nada. En modo programa, `programa.py emitir <id>`; si no, copia los archivos según `${CLAUDE_PLUGIN_ROOT}/specfounder/methodologies/generic-sdd.md`. **Las demás:** lanza el sub-agente `sf-emitter` (proceso en `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/emitter.md`; sin sub-agentes, síguelo en el hilo). Es transcripción a un formato fijo: no necesita el modelo fuerte. En modo programa, primero el alcance «común» y después uno por módulo cerrado, hasta 3 en paralelo.
2. A su vuelta, valida con `sf-validate` nivel 2. Si el emisor reporta un hueco en el spec, resuélvelo con el usuario; no se rellena inventando. Lo que haya que corregir se corrige en el borrador, se le dice al usuario y se vuelve a emitir: nunca solo en lo emitido.
3. `phase: emitido` (en modo programa ya está puesta: `emitir` la exige) y línea `EMIT` con las rutas (sf-checkpoint).
4. Entrega el handoff y nombra el siguiente paso (`sf-plan`), aunque la sesión se corte aquí. Nómbralo, no lo preguntes: en código, la pregunta de este turno es la del paso 5.
5. **Bloques opcionales** (solo código), antes de ofrecer el plan. Mira qué skills están instaladas: `sf-riesgos`, `sf-observabilidad`. Si no hay ninguna, sigue en el paso 6. Si las hay, un turno propio con una sola pregunta para los dos bloques:
   - Di qué del spec lo justifica, citando módulo o flujo: dinero, datos personales, acceso por roles, servicios de terceros, procesos en segundo plano, exposición a internet.
   - Recomienda sí o no para cada bloque. Sin nada de lo anterior, recomienda no.
   - Guarda la respuesta (sf-checkpoint): `riesgo` y `observabilidad`, `si` o `no`, y una línea NOTA con el motivo.
   - Con un "si", ejecuta esa skill antes de planificar; primero riesgo, después observabilidad.
   - Si emites una funcionalidad nueva sobre un spec ya emitido, vuelve a preguntar solo por lo nuevo.
6. Ofrece `sf-plan` (plan y tareas) y `sf-html` (documentación para personas).

**Después de emitir**, lo que el usuario decida y cambie el spec va también a su borrador (SPEC, CONTEXT o `adr/`) y se vuelve a emitir, con otra línea `EMIT`. Quien construye lee lo emitido, no el journal. Con un ADR no basta: si el SPEC decía «a decidir», pon ahí lo decidido.
