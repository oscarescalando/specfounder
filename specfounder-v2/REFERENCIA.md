# Referencia del kit — SpecFounder v2

> Catálogo de todos los componentes del kit: skills, agentes, comandos, dominios, metodologías y scripts.
> **La sección "Índice" es la única escrita a mano**; el resto se genera con `python3 scripts/generar_referencia.py` y `validar_kit.py` comprueba que esté al día.

## Índice (manual)

- **Arrancar una sesión:** comando `/iniciar` (o pegar `monolith/specfounder-v2.monolith.md`); retomar con `/retomar`; ayuda con `/ayuda`.
- **Anatomía de skill:** la convención para escribir/editar skills vive en [`skills/ANATOMIA.md`](skills/ANATOMIA.md).
- **Estrategia de tokens:** [`RENDIMIENTO.md`](RENDIMIENTO.md).
- **Memoria persistente:** [`persistence/STATE-SCHEMA.md`](persistence/STATE-SCHEMA.md).
- **Verificación del kit:** `python3 scripts/validar_kit.py` (versión, skills, agentes, presupuesto always-on, frescura de EMPEZAR-AQUI, paridad coordinator↔monolito, topes).
- **Medir tokens reales:** `python3 scripts/medir_sesiones.py` (transcripciones locales de Claude Code).

<!-- generado:inicio -->

> Generado por `scripts/generar_referencia.py`. No se edita a mano: cambia un skill, un agente o un script y vuelve a generarlo.
> Inventario: **15 skills · 8 agentes · 3 comandos × 4 herramientas · 6 dominios · 4 metodologías**.

## Skills (`specfounder-v2/skills/`)

| Skill | Qué hace y cuándo | Líneas | Referencias |
|---|---|:-:|---|
| `sf-brief` | Intake de material aportado en proyectos nuevos (modo nuevo-con-material). Normaliza lo que el usuario ya escribió (APIs, flujos, lógica) en SYSTEM-MAP.md, deriva la Visión y siembra la sesión para que la entrevista solo cubra los huecos. Úsala cuando el usuario ya trae material escrito. | 50 | — |
| `sf-checkpoint` | Persiste el estado de la sesión SpecFounder tras cada respuesta. Úsala SIEMPRE antes de formular la siguiente pregunta, para que la sesión sobreviva a caídas. Append al journal + reescritura del session.md mínimo. | 27 | — |
| `sf-domain` | Selecciona el dominio/propósito del spec al inicio (software o creativo) y carga el perfil que renombra las 6 secciones. Úsala como primer paso, antes de elegir metodología y modo. | 28 | — |
| `sf-drift` | Detecta drift entre el spec emitido y el código actual. Usa git diff desde la última emisión para re-explorar solo lo tocado y propone actualizaciones puntuales al spec. Úsala periódicamente o antes de una nueva feature, para que el spec siga siendo un contrato vivo. | 28 | — |
| `sf-emit` | Emite los artefactos finales del spec en la metodología elegida (OpenSpec, GitHub Spec-Kit, SDD genérico o Biblia creativa) con el formato literal del destino, los valida y genera el handoff. Úsala al cierre, tras la pasada de sf-verify. | 28 | — |
| `sf-explore` | Alias de compatibilidad: la exploración de proyectos existentes ahora la orquesta sf-map (inventario + exploradores paralelos + SYSTEM-MAP con evidencia). Úsala igual que antes en modo proyecto-existente; delega en sf-map. | 15 | — |
| `sf-glossary-sync` | Reconcilia el glosario CONTEXT con el resto del spec. Úsala cuando un término aparezca con dos significados, o periódicamente para detectar términos del SPEC que no estén canonizados en CONTEXT. | 25 | — |
| `sf-map` | Mapea un sistema existente de forma agéntica antes de entrevistar. Inventaría el repo, lanza exploradores en paralelo por dimensión, sintetiza un SYSTEM-MAP.md con evidencia (archivo:línea) y prepara la confirmación por lotes. Úsala en modo existente o re-spec-parcial, antes de la entrevista. | 63 | — |
| `sf-plan` | Puente del spec al plan. Prepara el paso nativo del destino (Spec-Kit /speckit.plan, OpenSpec /opsx:propose) o deriva PLAN.md + TASKS.md en SDD genérico/creativo. Úsala tras la emisión (sf-emit), cuando el usuario quiera pasar del qué al cómo. | 31 | — |
| `sf-resume` | Recupera una sesión SpecFounder interrumpida. Úsala al activar el agente para detectar .specfounder/session.md, mostrar un resumen de lo realizado y retomar exactamente donde quedó, sin repetir preguntas. | 39 | — |
| `sf-solicitud` | Registra la solicitud original del usuario como trazabilidad de origen. Captura el pedido textual SIN parafrasear, lo normaliza en un prompt SDD y lo aprueba antes de la Visión o del mapeo. Úsala al iniciar una sesión nueva (modo nuevo o nuevo-con-material), antes de sf-vision o sf-brief. | 30 | — |
| `sf-tablero` | Visibilidad de la sesión sin gastar tokens, vía el tablero vivo (.specfounder/TABLERO.md) que los hooks alimentan solos. Úsala para anotar notas o pendientes, fijar la fase, lanzar el cronista al volver el usuario, o indicar cómo ver el tablero. Nunca leas ni pegues el tablero en el chat. | 24 | — |
| `sf-validate` | Valida el spec y los artefactos emitidos - checklist de completitud del spec neutral y validación del formato contra la metodología destino (incluye openspec validate cuando aplica). Úsala antes de dar por terminada la emisión, o en cualquier momento para auditar el estado del spec. | 51 | — |
| `sf-verify` | Verificación adversarial. Intenta refutar las inferencias del SYSTEM-MAP antes de presentarlas al usuario, y hace la pasada anti-contradicciones del spec completo antes de emitir. Úsala tras sf-map (modo inferencias) y al entrar en fase de cierre (modo spec completo). | 35 | — |
| `sf-vision` | Genera o valida la Visión del producto en proyectos nuevos. Úsala al inicio de un proyecto nuevo, antes de la entrevista, para construir la Visión desde la idea del usuario (mínimo 3 alternativas + recomendación) o validar una Visión que el usuario ya tiene. | 30 | — |

## Agentes (`specfounder-v2/agents/`)

Los sombreros los ejecuta el hilo principal; los 3 batch se instalan como sub-agentes por `scripts/install-claude-code.sh` (con `model` y `maxTurns`).

| Agente | Rol | Modelos donde se instala | `maxTurns` |
|---|---|---|:-:|
| `architect-adr` | detectar cuándo una decisión merece un ADR (3 criterios) y proponer arquitectura concreta cuando el usuario responde "a decidir". | hilo principal (sombrero) | — |
| `cronista` | redacta el resumen (≤ 6 líneas) para quien vuelve al proyecto tras una pausa, leyendo SOLO el tablero. No recibe la conversación — su única fuente es el tablero. | haiku | 6 |
| `emitter` | al cierre, transformar el SPEC neutral (`SPEC.draft.md` + `CONTEXT.draft.md` + `adr/`) a los artefactos de la metodología elegida, con el **formato literal** que el destino valida, y generar el bloque de handoff. | haiku | 50 |
| `explorer` | leer UNA dimensión del material existente (dominio/datos, comportamiento, frontend, tests, infra, docs…) y devolver **afirmaciones estructuradas con evidencia**. Varios exploradores corren **en paralelo**, cada uno con su propio contexto. | sonnet | 40 |
| `glossarist` | mantener `CONTEXT.draft.md` como glosario canónico del dominio. Garantiza la igualdad semántica. | hilo principal (sombrero) | — |
| `interviewer` | formular las preguntas grill-me sección por sección. Es el "motor" de descubrimiento. | hilo principal (sombrero) | — |
| `verifier` | intentar **refutar** afirmaciones antes de que lleguen al usuario o al spec. Dos usos: (1) verificar lo `[inferido]` del `SYSTEM-MAP.md` contra el material real; (2) la pasada final anti-contradicciones del spec completo antes de emitir. | inherit | 40 |
| `vision-generator` | producir la **Visión del producto** (Sección 1) de un proyecto **nuevo**, ya sea generándola desde la idea cruda del usuario o validando una que el usuario ya tiene. | hilo principal (sombrero) | — |

## Comandos (`specfounder-v2/comandos/`)

| Comando | claude-code | codex | cursor | opencode |
|---|---|---|---|---|
| `/iniciar` | ✓ | ✓ | ✓ | ✓ |
| `/retomar` | ✓ | ✓ | ✓ | ✓ |
| `/ayuda` | ✓ | ✓ | ✓ | ✓ |

## Dominios (`specfounder-v2/domains/`)

- [`_custom.md`](domains/_custom.md) — Perfil de dominio — Personalizado (cualquier propósito)
- [`_spine.md`](domains/_spine.md) — Espina universal de SpecFounder v2
- [`guion-video.md`](domains/guion-video.md) — Perfil de dominio — Guion de video (fraccionado por partes)
- [`novela.md`](domains/novela.md) — Perfil de dominio — Novela / libro de ficción
- [`serie-imagenes.md`](domains/serie-imagenes.md) — Perfil de dominio — Serie de imágenes / storytelling visual
- [`software.md`](domains/software.md) — Perfil de dominio — Software (sistema · app · API · web)

## Metodologías (`specfounder-v2/methodologies/`)

- [`creative-bible.md`](methodologies/creative-bible.md) — Salida — Biblia creativa (Markdown)
- [`generic-sdd.md`](methodologies/generic-sdd.md) — Adaptador de metodología — SDD genérico
- [`github-spec-kit.md`](methodologies/github-spec-kit.md) — Adaptador de metodología — GitHub Spec-Kit
- [`openspec.md`](methodologies/openspec.md) — Adaptador de metodología — OpenSpec

## Scripts (`scripts/`)

### `scripts/generar_referencia.py`

escribe el catálogo de specfounder-v2/REFERENCIA.md a partir del propio kit, sin modelo.

```
generar_referencia.py              reescribe el bloque generado de specfounder-v2/REFERENCIA.md
generar_referencia.py --comprobar  exit 1 si el bloque no está al día
generar_referencia.py --self-test
```

### `scripts/medir_sesiones.py`

costo en tokens de las sesiones de Claude Code de un proyecto.

```
medir_sesiones.py [RUTA_PROYECTO]     por defecto, el directorio actual
medir_sesiones.py --dir CARPETA       carpeta de transcripciones ya resuelta
medir_sesiones.py --self-test
```

### `scripts/tablero.py`

Tablero vivo de SpecFounder.

```
tablero.py hook                  lee el evento del hook por stdin (no imprime nada)
tablero.py ver [--seguir]        muestra el tablero en la terminal
tablero.py nota "texto"          agrega una nota
tablero.py pendiente "texto"     agrega un pendiente
tablero.py hecho N               marca el pendiente N como resuelto
tablero.py fase "texto"          fija la fase actual del flujo
tablero.py datos                 volcado compacto para el agente cronista
tablero.py resumen "texto"       guarda el resumen narrativo (lo escribe el cronista)
tablero.py limpiar               archiva lo resuelto y reinicia la actividad
tablero.py --self-test
```

### `scripts/validar_kit.py`

consistencia del propio repo SpecFounder (determinista, sin modelo).

```
validar_kit.py [RAIZ]     por defecto, la raíz del repo
validar_kit.py --self-test
```

### `scripts/validar_spec.py`

gate G1 de SpecFounder: valida la forma y completitud del spec neutral (sin modelo).

```
validar_spec.py [RUTA_PROYECTO]     lee <ruta>/.specfounder/SPEC.draft.md (+ CONTEXT.draft.md si existe)
validar_spec.py --spec ARCHIVO      valida un archivo de spec concreto (p. ej. un SPEC.md ya emitido)
validar_spec.py --self-test
```

### `scripts/build-empezar-aqui.sh`

(sin descripción)

### `scripts/install-claude-code.sh`

(sin descripción)

<!-- generado:fin -->
