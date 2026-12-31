---
name: sf-tablero
description: Visibilidad de la sesión sin gastar tokens, vía el tablero vivo (.specfounder/TABLERO.md) que los hooks alimentan solos. Úsala para anotar notas o pendientes, fijar la fase, lanzar el cronista al volver el usuario, o indicar cómo ver el tablero. Nunca leas ni pegues el tablero en el chat.
---

# sf-tablero — Visibilidad sin tokens

El tablero (`TABLERO.md` + `.tablero.json` en `.specfounder/`) lo actualizan los hooks de Claude Code solos: plan, trabajo delegado con su costo, consultas y respuestas, archivos tocados y contexto del último turno. 0 tokens del hilo.

## Regla principal

**Nunca leas el tablero ni lo pegues en el chat**: responde con el enlace (`cat .specfounder/TABLERO.md` en otra terminal, o `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tablero.py" ver`). El tablero es para la persona; pegarlo consume lo que ahorra.

## Qué sí hace el hilo

- **Fase:** al cambiar de fase, `tablero.py fase "entrevista — S2"` (y en el corte por fase, `fase "cerrada — retomar con S3.R1"`).
- **Notas y pendientes** que los hooks no ven: `tablero.py nota "..."`, `tablero.py pendiente "..."`, `tablero.py hecho N`.
- **Al volver el usuario tras una pausa:** lanza el sub-agente `sf-cronista` para que redacte el resumen (≤ 6 líneas, leyendo solo el tablero).
- **Contexto alto:** los hooks avisan al hilo con un mensaje `[SpecFounder] Contexto…`; no hay que mirar el tablero. Aplica `<corte_por_fase>` del coordinator. El corte es el 65 % de la ventana (máximo 150k tokens); se ajusta con `SPECFOUNDER_UMBRAL_CONTEXTO`.
- **Respuesta sin guardar:** otro mensaje `[SpecFounder]` avisa si la última respuesta del usuario no ha llegado a disco. Haz lo que dice, con sf-checkpoint.
- Si un hook falla o el tablero no existe, continúa normal: un fallo del tablero nunca frena la sesión.

## Paradas

- El tablero es visualización, no estado: la fuente de verdad de la sesión sigue siendo `session.md` + `journal.md`. Nunca decidas nada desde el tablero.
