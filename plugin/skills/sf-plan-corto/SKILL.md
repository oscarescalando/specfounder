---
name: sf-plan-corto
description: Carril corto de planificación — plan por fases sin SPEC completo para cambios pequeños y bien entendidos, validado con plan.py. Úsala cuando el cambio no justifica entrevista+spec (fix acotado, feature chica, refactor) y no toca decisiones difíciles de revertir.
---

# sf-plan-corto — Plan de 1-3 fases, sin fundación de spec

El carril largo (entrevista → SPEC → plan) paga por proyectos. Un fix o una feature chica no lo paga: este carril produce **solo** el plan, en cortes verticales que funcionan solos.

## Criterio de entrada (antes de escribir nada)
El cambio cumple los 3: ≤ 3 fases, ninguna decisión difícil de revertir ni sorprendente (candidata a ADR), sin ambigüedad que necesite más de 1 pregunta. Si falla alguno → carril largo (`sf-solicitud`). Si a mitad del carril aparece una decisión ADR → paras y escalas.

## Pasos (en orden)
1. **Pregunta única si hace falta** (va sola en su turno): la única ambigüedad que el plan no puede resolver solo.
2. **Escribe el plan** en `docs/planes/<slug>/plan.md`, en el formato literal que consume `plan.py`:

```markdown
# Plan — <qué resuelve, en una frase>

<1-3 líneas de contexto>

## Fase 1 — <corte vertical que funciona solo>
- [ ] <paso concreto y verificable>
- [ ] <paso, incluido su error path>

## Fase 2 — …
```

   Cada fase es **demostrable de punta a punta** (endpoint que responde, pantalla que pinta), no una capa (no "fase de modelos", "fase de controladores"). Cada paso: una frase que se puede marcar hecha sin discutir.
3. **Valida la forma:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan.py" validar docs/planes/<slug>` — ningún paso sin leer, fases no vacías. FAIL → corrige.
4. **Manejo durante la ejecución:** `plan.py siguiente` muestra el paso que toca; al completarlo, marca `[x]` en el archivo; `plan.py estado` da el avance por fase. Ejecuta los pasos con sf-implementar, que acepta la carpeta del plan como RUTA, o directamente si son triviales.
5. **Cierre:** última fase completa → journal NOTA (`plan corto <slug> completo`) y propone si el cambio merece retro (`sf-retro`).

## Salida
`docs/planes/<slug>/plan.md` validado + la primera acción concreta indicada (`plan.py siguiente`).

## Paradas
- El criterio de entrada no se cumple → carril largo, lo dices en una línea.
- Decisión ADR detectada a mitad → paras y escalas, no decides dentro del carril corto.
