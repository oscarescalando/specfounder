---
name: sf-plan
description: Puente del spec al plan. Prepara el paso nativo del destino (Spec-Kit /speckit.plan, OpenSpec /opsx:propose) o deriva PLAN.md + TASKS.md en SDD genérico/creativo. Úsala tras la emisión (sf-emit), cuando el usuario quiera pasar del qué al cómo.
---

# sf-plan — Del spec al plan

Si el destino ya planifica, prepáralo y lánzalo; no lo dupliques. No planifiques sobre un spec que no pasó sf-validate. Si `session.md` dice `riesgo: "si"` u `observabilidad: "si"`, su documento (RIESGOS.md, OBSERVABILIDAD.md) va antes que el plan y entra como contexto en cualquier destino. Si en código esos campos están vacíos, falta preguntarlo: hazlo antes de planificar (sf-emit, paso 5).

**Antes de escribir el plan, busca «a decidir» en el spec.** Si queda algo, este turno acaba preguntándolo, con una propuesta concreta (qué producto o qué valor, no «uno que cumpla…»): no escribas aún PLAN.md ni TASKS.md. Lo que decida el usuario sustituye al «a decidir» en el borrador, y se vuelve a emitir. Va además a un ADR solo si cumple los tres criterios: un proveedor que se cambia en unos días no lleva. Lo que puede esperar dice hasta cuándo: «a decidir en la Fase 3». El gate G7 no pasa con una decisión pendiente de la fase que toca construir.

**github-spec-kit:** indica `/speckit.plan` sobre el primer módulo P1 (después `/speckit.tasks`; `/speckit.analyze` para consistencia). Aporta como contexto los ADRs y la Sección 5, que el spec.md no contiene.

**openspec:** propone la cola de cambios, uno por módulo P1 y luego P2, cada uno en una frase, e indica `/opsx:propose <primer-cambio>`. Su design.md respeta los ADRs.

**generic-sdd / creative-bible:** los derivas tú desde las plantillas, sin inventar otro formato:
1. `PLAN.md` ← `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/plan.template.md`: fases P1 → P2 → P3; cada una entrega algo usable de punta a punta. En creativo, orden de producción de las piezas.
2. `TASKS.md` ← `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/tasks.template.md`. En modo programa, en la carpeta del módulo. Una línea por tarea:
   `- [ ] TG-2 · <tarea> · cubre S3.Módulo-X · prueba: SC-1 · depende: TG-1 · archivos: src/x`
   - `cubre` y `prueba` son obligatorios: apuntan a un módulo o un flujo del SPEC (§3 o §4, no al título de la sección) y a un criterio SC-n.
   - `prueba` admite varios ids. Cada control de un bloque aplicado (CR-n de riesgo, CO-n de observabilidad) debe quedar en alguna tarea: `prueba: SC-1, CR-2`. Súmalo a la tarea que construye esa parte; crea una nueva solo si es trabajo aparte.
   - `depende` y `archivos` permiten trabajar en paralelo sin choques; sin `archivos`, la tarea va sola.
   - Una responsabilidad por tarea. Sin estimaciones inventadas.
   - Si existe `docs/DISENO.md` (skill sf-diseno), la FASE 1 incluye las sub-actividades base de diseño: plantilla de estilos (`.specfounder/plantillas/`) y los layouts del §3 con sus menús por perfil (§4). La configuración fina puede venir después; la base no queda para el final.
3. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validar_preparacion.py"` hasta PASS. Una tarea que no traza sobra, o falta en el spec.

Si el equipo lleva issues: `tareas.py issue TG-n` da el texto de cada uno. Publícalos solo si el usuario lo pide.

Cierra con una línea NOTA en el journal: qué se planificó o qué comando quedó indicado. Si ofreces el paso siguiente (construir con `sf-implementar`, documentar con `sf-html`), di cuál recomiendas y deja esa misma pregunta en «Siguiente acción».
