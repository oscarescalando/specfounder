---
name: sf-checkpoint
description: Guarda cada respuesta de la sesión SpecFounder con una sola orden (sesion.py escribe journal.md y session.md). Úsala SIEMPRE antes de formular la siguiente pregunta, para que la sesión sobreviva a caídas.
---

# sf-checkpoint — Guardar antes de preguntar

Tras CADA respuesta del usuario, en este orden. Basta cargar esta skill una vez por sesión; después, repite la orden.

**1. Los borradores que cambian**, con los títulos de su plantilla, porque los scripts los buscan. Van en `.specfounder/`, no en la raíz del proyecto; en la sesión de un módulo, solo su SPEC va en la carpeta del módulo.
- `CONTEXT.draft.md` (`${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/context.template.md`): en el turno en que aparece un término.
- `.specfounder/adr/NNNN-slug.md` (`${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/adr.template.md`): si hubo decisión irreversible.
- `SPEC.draft.md` (`${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/spec.template.md`): al cerrar una sección, antes de darla por `completa`.

**2. La respuesta y lo que toca ahora:**

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sesion.py" guardar <<'SESION'
evento: S3.R2 ✅ · Q1 acepta a · Q2 «facturar sin conexión, no»
current_question_id: S3.R3

## Siguiente acción
<la ronda entera, tal como la verá el usuario: preguntas, opciones y tu recomendación>

## Ramas abiertas
- [ ] <lo que queda por cerrar>
SESION
```

- `evento:` es la línea del journal, sin fecha. Recoge también lo que el usuario añadió sin que se lo preguntaras: lo que no llega al journal ni a un borrador se pierde. Uno por cada cosa que ha pasado, con su prefijo: `SEL` · `SOL` · `MAP` · `S{n}.R{m}` · `S{n}.Q{m} ✅/❌` · `S{n}.LOTE` · `CIERRE.R{m}` · `CANON` · `ADR-NNNN` · `EMIT` · `CORTE` · `NOTA`.
- Los campos de `session.md` que cambian, uno por línea y con su nombre: `phase: cierre`, `s3_elementos: completa`, `riesgo: si`. Lo que no nombras se conserva. La hora, la sección en curso y las cuentas del glosario y los ADR las pone el script.
- «Siguiente acción» es lo único que queda para repetir la pregunta si la sesión se corta. Si cuenta lo que vas a hacer («preguntar los roles») en vez de preguntarlo, no se guarda.
- «Ramas abiertas», solo si cambian; `ninguna` las vacía.
- Si solo ha pasado una `NOTA`, un `CANON` o un `ADR-NNNN`, basta su `evento:`: la pregunta pendiente es la misma.
- En la sesión de un módulo: `guardar --modulo <id>`.

**3. Solo entonces, pregunta.** Con «Guardado» ya está en disco; una consulta (AskUserQuestion) puede ir en el mismo mensaje, detrás de la orden. Con `✗` no se ha escrito nada: corrige lo que dice y repite. Con `· aviso:` sí se ha guardado: resuélvelo antes de preguntar. Si dice «Abre ya», empieza una fase: lee esas guías antes de preguntar, porque dicen qué hay que preguntar en ella.

`sesion.py comprobar` dice si la sesión se puede retomar tal como está en disco.

**Sin el script** (no hay python3, o la terminal no admite `<<`), a mano y en este orden: una línea al final de `journal.md`, sin tocar las anteriores (`- <fecha ISO en UTC> · <prefijo> · <resumen>`), y `session.md` entero, con la siguiente acción literal (esquema en `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/STATE-SCHEMA.md`). Sin acceso a archivos: reimprime el cursor tras cada turno y el journal cada ~5, y pide que se guarden.
