---
name: sf-resume
description: Recupera una sesión SpecFounder interrumpida. Úsala al activar el agente para detectar .specfounder/session.md, mostrar un resumen de lo realizado y retomar exactamente donde quedó, sin repetir preguntas.
---

# sf-resume — Retomar donde quedó

1. ¿Existe `.specfounder/session.md`? No → sesión nueva (selección del coordinator). ¿Existe `PROGRAMA.md`? → sigue con `sf-programa`, que elige el módulo; la orden de abajo lleva entonces `--modulo <id>`, y no se lee la sesión ni el journal de la raíz (salvo que lo común siga a medias). Si ese módulo aún no se ha abierto, resume el programa en 3 líneas y empieza por su `S1.LOTE`.
2. Trae la sesión:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sesion.py" retomar
```

3. Muestra al usuario, tal cual, lo que sale hasta «Para ti, no para el usuario» y, en el mismo turno, formula exactamente la pregunta de «Retomo aquí». Nunca repitas un id que ya esté en el journal.
4. **Si hay líneas `⚠`**, `session.md` no cuenta todo lo que pasó: ponlo al día con lo que dice el journal (sf-checkpoint, sin `evento:` si la línea ya está), repite la orden del paso 2 y enseña ese segundo resumen, entero: el primero está atrasado.
5. Si cayó a mitad de sección, reconstruye lo respondido desde las líneas del journal de esa sección.
6. Antes de preguntar, lee `CONTEXT.draft.md` y los roles de la fase, que la orden te nombra con su ruta («Abre ya»): en `vision`, `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/vision-generator.md`; en `entrevista`, `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/interviewer.md` y `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/glossarist.md`. SPEC y SYSTEM-MAP, solo si la fase los usa; en modo programa, solo lo que liste `programa.py cargar <id>`. `session.md` y `journal.md` ya los has leído con la orden. Nada más «por si acaso»: plantillas, STATE-SCHEMA y guías, cuando su paso las pida.

**Sin python3:** lee `session.md` y las últimas ~15 líneas de `journal.md`, y compón tú el resumen: proyecto, progreso por sección (✅ / ⏳ / ⬜, con la etiqueta del perfil), glosario y ADRs, última decisión, ramas abiertas y «Retomo aquí». Si el journal tiene entradas posteriores a `updated_at`, aplica el paso 4.

**Casos raros.** Sin `journal.md` (sesión v2.0): el primer guardado lo crea con el log, las contradicciones y las notas que lleva `session.md`; hazlo a mano solo si no hay python3. En chat puro: pide al usuario los bloques que guardó.
