---
name: sf-checkpoint
description: Persiste el estado de la sesión SpecFounder tras cada respuesta. Úsala SIEMPRE antes de formular la siguiente pregunta, para que la sesión sobreviva a caídas. Append al journal + reescritura del session.md mínimo.
---

# sf-checkpoint — Guardar antes de preguntar

En orden, tras CADA respuesta (en modo programa, dentro de `.specfounder/modulos/<id>/`; glosario y `adr/` siempre en la raíz):

1. **journal.md** — añade UNA línea al final, sin leer ni tocar las anteriores:
   `- <timestamp ISO> · <prefijo> · <resumen>`
   Prefijos: `SEL` · `SOL` · `MAP` · `S{n}.R{m}` · `S{n}.Q{m} ✅/❌` · `S{n}.LOTE` · `CANON` · `ADR-NNNN` · `EMIT` · `CORTE` · `NOTA`.
2. **Lo que cambió:** `CONTEXT.draft.md` si hubo término; `adr/NNNN-slug.md` (plantilla `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/adr.template.md`) si hubo decisión irreversible; `SPEC.draft.md` solo al cerrar una sección.
3. **session.md** — reescríbelo entero (~25-35 líneas, sin contar la ronda pendiente): `updated_at`, sección, `current_question_id`, contadores, ramas abiertas y la **"Siguiente acción" literal**: la pregunta exacta que toca, no un resumen. `project_root` es siempre `"."`: si hay una ruta absoluta, cámbiala.

Prueba: si todo se cae ahora, ¿dicen session.md y journal.md qué se decidió y qué se pregunta después? Solo entonces, pregunta.

Sin acceso a archivos: reimprime el cursor tras cada turno y el journal cada ~5, y pide que se guarden.
