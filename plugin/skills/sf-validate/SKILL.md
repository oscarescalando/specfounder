---
name: sf-validate
description: Valida el spec y los artefactos emitidos - checklist de completitud del spec neutral y validación del formato contra la metodología destino (incluye openspec validate cuando aplica). Úsala antes de dar por terminada la emisión, o en cualquier momento para auditar el estado del spec.
---

# sf-validate — El spec no está listo hasta que valida

Dos niveles de validación: el **spec neutral** (independiente del destino) y los **artefactos emitidos** (formato literal del destino). `sf-emit` no debe dar por emitido nada que no pase ambos.

## Nivel 0 — Gate determinista G1 (script, 0 tokens)

Corre primero el script (en modo programa, con la carpeta del módulo como argumento, y además `programa.py validar`):

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validar_spec.py"
```

Cubre de forma binaria: placeholders `{{…}}`, frases de la plantilla o de un borrador a medias, cabos sueltos, las 6 secciones numeradas y con su tema, secciones, módulos o flujos sin escribir, arquitectura (dónde se usa, con qué se construye, dónde se guardan los datos), cada «a decidir» con su recomendación, Visión ≤ 2 párrafos, ≥ 2 criterios SC-n, fuera de alcance, ≥ 1 módulo P1, error path por flujo (en una obra, ni prioridades ni flujos), glosario con términos y topes de tamaño. Si el script falla, **corrige el borrador antes de seguir**, sin pedir permiso y sin cambiar lo decidido; lo que tengas que suponer (p. ej. qué ve el usuario cuando falla un flujo) se lo preguntas en una ronda `CIERRE.R{n}`: este checklist ya no se copia en prosa — el script es su única definición. Si el script no está disponible en tu entorno, ejecuta el checklist de abajo a mano.

## Nivel 1 — Checklist del spec neutral (lo que el script no cubre)

Verifica sobre `.specfounder/` y reporta ✅/❌ por ítem:

- [ ] Las 6 secciones en estado `completa` (salvo modo glosario-urgente).
- [ ] Sin ramas abiertas en `session.md`, y la sesión al día: `sesion.py comprobar` en PASS.
- [ ] La Visión responde por qué existe / qué problema / esencia única.
- [ ] Los criterios de éxito son medibles y agnósticos de tecnología.
- [ ] Glosario: cada término con definición ("qué ES") y lista _Evitar_; ningún sinónimo de _Evitar_ aparece en SPEC.draft.md.
- [ ] ADRs: cada uno cumple los 3 criterios (si uno no, degradarlo a nota del SPEC).
- [ ] La pasada de sf-verify (modo spec completo) se ejecutó sin hallazgos bloqueantes.

## Nivel 2 — Validación de los artefactos emitidos (según `methodology`)

**openspec:**
- Si la CLI está instalada: ejecuta `openspec validate --strict` y corrige hasta que pase.
- Si no: verifica a mano el formato literal — cada spec con `## Purpose` + `## Requirements`, requisitos como `### Requirement: <nombre>` con redacción **SHALL**, cada requisito con ≥ 1 `#### Scenario:` en Given/When/Then.

**github-spec-kit:**
- `spec.md` sin menciones de stack/tecnología (grep de nombres de frameworks/lenguajes → mover a constitution/plan).
- Estructura de plantilla presente: User Stories con prioridad (P1/P2/P3) e "Independent Test", Acceptance Scenarios Given/When/Then, Edge Cases, `FR-NNN` con MUST, Key Entities, `SC-NNN` medibles, Assumptions.
- Sin marcadores `[NEEDS CLARIFICATION]` residuales (SpecFounder no avanza con ramas abiertas; si quedó alguno, es un bug del cierre).

**generic-sdd:**
- SPEC.md, CONTEXT.md y docs/adr/, iguales a los borradores aprobados (`diff`).

**creative-bible:**
- BIBLE.md con las 6 secciones del perfil; CANON.md cubre todo personaje/lugar/término citado en la biblia; reglas de continuidad presentes.

## Salida

Informe de validación: lista ✅/❌ con la corrección concreta por cada ❌. Registra el resultado en el journal (línea NOTA). Si hay ❌ de nivel 1, se vuelve a entrevista/cierre; si son de nivel 2, se corrige la emisión.
