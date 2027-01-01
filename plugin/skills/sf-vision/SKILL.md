---
name: sf-vision
description: Genera o valida la Visión del producto en proyectos nuevos. Úsala al inicio de un proyecto nuevo, antes de la entrevista, para construirla desde la idea del usuario (mínimo 3 alternativas y una recomendación) o validar una que ya tiene.
---

# sf-vision — Fijar el norte

1. Lee `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/vision-generator.md`. Pregunta si quiere **construirla** contigo (recomiéndalo si aún no la tiene escrita) o **aportarla**, y sigue esa ruta.
2. Al construirla, las alternativas van enteras en «Siguiente acción» (sf-checkpoint) antes de enseñarlas: si la sesión se cae, no habrá que inventarlas otra vez.
3. Innegociable: máximo 2 párrafos que digan por qué existe, qué problema resuelve y cuál es su esencia única. La elige o confirma el usuario, sola en su turno.
4. Escríbela en `SPEC.draft.md` §1 (en modo programa, en `PROGRAMA.md`) y guarda `evento: S1.Q1 ✅ · visión: <la elegida y lo anexado>` con `vision_mode: generada` (o `aportada`).
5. Empieza la entrevista: abre `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/interviewer.md` y `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/glossarist.md`. De la Sección 1 queda por preguntar el usuario principal, los criterios de éxito y el fuera de alcance; qué es y qué problema resuelve ya no se preguntan.
