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
> Inventario: **27 skills · 15 agentes · 3 comandos × 4 herramientas · 7 dominios · 4 metodologías**.

## Skills (`specfounder-v2/skills/`)

| Skill | Qué hace y cuándo | Líneas | Referencias |
|---|---|:-:|---|
| `sf-brief` | Intake de material aportado en proyectos nuevos (modo nuevo-con-material). Normaliza lo que el usuario ya escribió (APIs, flujos, lógica) en SYSTEM-MAP.md, deriva la Visión y siembra la sesión para que la entrevista solo cubra los huecos. Úsala cuando el usuario ya trae material escrito. | 50 | — |
| `sf-capacidad` | Inventaría la capacidad de verificación del proyecto destino — tests, typecheck, lint, CI — con capacidad.py y fija con qué comando se verificará cada tarea. Úsala al empezar a implementar o cuando cambia el stack; sin capacidad declarada, sf-implementar no sabe cuándo una tarea está hecha. | 21 | — |
| `sf-checkpoint` | Guarda cada respuesta de la sesión SpecFounder con una sola orden (sesion.py escribe journal.md y session.md). Úsala SIEMPRE antes de formular la siguiente pregunta, para que la sesión sobreviva a caídas. | 40 | — |
| `sf-crear-regla` | Destila una convención aprendida en UNA regla del proyecto destino y la instala donde cada IDE la lee (CLAUDE.md/AGENTS.md, .cursor/rules, .cursorrules). Úsala cuando sf-retro o una revisión detecta un patrón que debe valer siempre, no solo esta vez. | 24 | — |
| `sf-diseno` | Crea la guía de diseño de vistas/UI (tokens, layouts, menús por perfil, componentes, pantallas, acceso seguro) y la plantilla base de estilos: paso a paso, copiar de un diseño existente, desde plantilla o extrayendo de ejemplos. Exige primero una paleta de colores. Úsala al diseñar la interfaz. | 31 | `componentes-tailwind.css`, `componentes.html`, `diseno.template.md`, `plantilla-tailwind.md`, `tokens-tailwind.css` |
| `sf-documentar` | Actualiza la documentación del proyecto destino tras una fase o un release — delega en el sub-agente sf-documentador (haiku, turnos acotados) para proponer parches mínimos. Úsala al cerrar fase o release, no por cada tarea. | 21 | — |
| `sf-domain` | Selecciona el dominio/propósito del spec al inicio (software o creativo) y carga el perfil que renombra las 6 secciones. Úsala como primer paso, antes de elegir metodología y modo. | 29 | — |
| `sf-drift` | Detecta drift entre el spec emitido y el código actual. Usa git diff desde la última emisión para re-explorar solo lo tocado y propone actualizaciones puntuales al spec. Úsala periódicamente o antes de una nueva feature, para que el spec siga siendo un contrato vivo. | 28 | — |
| `sf-emit` | Emite los artefactos finales del spec en la metodología elegida (OpenSpec, GitHub Spec-Kit, SDD genérico o Biblia creativa) con el formato literal del destino, los valida y genera el handoff. Úsala al cierre, tras la pasada de sf-verify. | 22 | — |
| `sf-glossary-sync` | Reconcilia el glosario CONTEXT con el resto del spec. Úsala cuando un término aparezca con dos significados, o periódicamente para detectar términos del SPEC que no estén canonizados en CONTEXT. | 25 | — |
| `sf-html` | Genera la documentación HTML del spec para personas — mapa de relaciones entre módulos, ediciones, glosario y decisiones en un solo archivo. Úsala al cerrar un módulo o el spec, o cuando el usuario quiera ver o compartir lo especificado. | 16 | — |
| `sf-implementar` | Ejecuta TASKS.md tarea a tarea delegando en el sub-agente sf-implementador, con gate G7, verificación contra el SC y un commit por tarea. Úsala cuando ya hay spec y tareas, o un plan corto, y toca construir en el proyecto destino. | 25 | — |
| `sf-implementar-fase` | Implementa una fase completa de TASKS.md en lote — tareas independientes en implementadores paralelos, cada una verificada contra su SC, con corte y aprobación al final. Úsala para avanzar por fases enteras en lugar de tarea a tarea. | 18 | — |
| `sf-map` | Mapea un sistema existente de forma agéntica antes de entrevistar. Inventaría el repo, lanza exploradores en paralelo por dimensión, sintetiza un SYSTEM-MAP.md con evidencia (archivo:línea) y prepara la confirmación por lotes. Úsala en modo existente o re-spec-parcial, antes de la entrevista. | 63 | — |
| `sf-observabilidad` | Observabilidad opcional con OpenTelemetry sobre un spec ya emitido — qué flujos seguir, con qué pasos y cómo probarlo, en cualquier lenguaje. Úsala cuando el usuario acepta aplicarla tras emitir, o la pide para un flujo. | 30 | `arranque.md` |
| `sf-plan` | Puente del spec al plan. Prepara el paso nativo del destino (Spec-Kit /speckit.plan, OpenSpec /opsx:propose) o deriva PLAN.md + TASKS.md en SDD genérico/creativo. Úsala tras la emisión (sf-emit), cuando el usuario quiera pasar del qué al cómo. | 29 | — |
| `sf-plan-corto` | Carril corto de planificación — plan por fases sin SPEC completo para cambios pequeños y bien entendidos, validado con plan.py. Úsala cuando el cambio no justifica entrevista+spec (fix acotado, feature chica, refactor) y no toca decisiones difíciles de revertir. | 39 | — |
| `sf-programa` | Conduce proyectos grandes repartidos en módulos relacionados — lo común en PROGRAMA.md, una sesión por módulo y contratos entre ellos. Úsala con 8 o más módulos, varias ediciones o planes, varias personas, o al retomar un proyecto con PROGRAMA.md. | 51 | — |
| `sf-resume` | Recupera una sesión SpecFounder interrumpida. Úsala al activar el agente para detectar .specfounder/session.md, mostrar un resumen de lo realizado y retomar exactamente donde quedó, sin repetir preguntas. | 22 | — |
| `sf-retro` | Retrospectiva del ciclo en 3 preguntas — qué el spec no vio, qué se hizo dos veces y qué regla nueva emerge; deja el aprendizaje en el journal y propón regla o re-spec. Úsala al cerrar una fase grande, un release o el proyecto. | 26 | — |
| `sf-revisar` | Revisión por capas según el riesgo real del diff — clasifica con clasificar_riesgo.py y solo escala a sub-agentes de revisión (calidad, seguridad, refutador) cuando el nivel lo pide. Úsala tras implementar una tarea, una fase o antes de un release. | 27 | — |
| `sf-riesgos` | Matriz de riesgo opcional sobre un spec ya emitido — seguridad, fallos técnicos y riesgos del proyecto, con controles que pasan a tareas. Úsala cuando el usuario acepta aplicarla tras emitir, o la pide para un proyecto o funcionalidad. | 34 | — |
| `sf-solicitud` | Registra la solicitud original del usuario como trazabilidad de origen. Captura el pedido textual SIN parafrasear, lo normaliza en un prompt SDD y lo aprueba antes de la Visión o del mapeo. Úsala al iniciar una sesión nueva (modo nuevo o nuevo-con-material), antes de sf-vision o sf-brief. | 30 | — |
| `sf-tablero` | Visibilidad de la sesión sin gastar tokens, vía el tablero vivo (.specfounder/TABLERO.md) que los hooks alimentan solos. Úsala para anotar notas o pendientes, fijar la fase, lanzar el cronista al volver el usuario, o indicar cómo ver el tablero. Nunca leas ni pegues el tablero en el chat. | 25 | — |
| `sf-validate` | Valida el spec y los artefactos emitidos - checklist de completitud del spec neutral y validación del formato contra la metodología destino (incluye openspec validate cuando aplica). Úsala antes de dar por terminada la emisión, o en cualquier momento para auditar el estado del spec. | 51 | — |
| `sf-verify` | Verificación adversarial. Intenta refutar las inferencias del SYSTEM-MAP antes de presentarlas al usuario, y busca contradicciones en el spec completo antes de emitir. Úsala tras sf-map (modo inferencias) y al entrar en cierre (modo spec completo). | 16 | — |
| `sf-vision` | Genera o valida la Visión del producto en proyectos nuevos. Úsala al inicio de un proyecto nuevo, antes de la entrevista, para construirla desde la idea del usuario (mínimo 3 alternativas y una recomendación) o validar una que ya tiene. | 12 | — |

## Agentes (`specfounder-v2/agents/`)

Los sombreros los ejecuta el hilo principal; los demás se instalan como sub-agentes por `scripts/install-claude-code.sh` (con `model` y `maxTurns`).

| Agente | Rol | Modelos donde se instala | `maxTurns` |
|---|---|---|:-:|
| `analista-riesgos` | escribir el borrador de `RIESGOS.md` a partir de un spec ya emitido. Propone; quien acepta o aprueba es el usuario, en el hilo. | inherit | 40 |
| `architect-adr` | detectar cuándo una decisión merece un ADR (3 criterios) y proponer arquitectura concreta cuando el usuario responde "a decidir". | hilo principal (sombrero) | — |
| `cronista` | redacta el resumen (≤ 6 líneas) para quien vuelve al proyecto tras una pausa, leyendo SOLO el tablero. No recibe la conversación — su única fuente es el tablero. | haiku | 6 |
| `depurador` | diagnosticar un fallo que el implementador no resolvió — causa raíz y fix mínimo propuesto. NO modifica nada: sin Write/Edit, el fix lo aplica el hilo o el implementador siguiente. | sonnet | 40 |
| `documentador` | proponer parches MÍNIMOS de documentación para el alcance de una fase o release, sin reescribir lo que no cambió. No aplica nada: devuelve parches que el hilo aplica y valida. | haiku | 25 |
| `emitter` | al cierre, transformar el SPEC neutral (`SPEC.draft.md` + `CONTEXT.draft.md` + `adr/`) a los artefactos de la metodología elegida, con el **formato literal** que el destino valida, y generar el bloque de handoff. | haiku | 50 |
| `evaluador-calidad` | revisar un diff contra los criterios del SPEC — correctitud, casos borde, pruebas y claridad — y devolver hallazgos con evidencia. Solo lectura: no modifica nada. | inherit | 30 |
| `explorer` | leer UNA dimensión del material existente (dominio/datos, comportamiento, frontend, tests, infra, docs…) y devolver **afirmaciones estructuradas con evidencia**. Varios exploradores corren **en paralelo**, cada uno con su propio contexto. | sonnet | 40 |
| `glossarist` | mantener `CONTEXT.draft.md` como glosario canónico del dominio. Garantiza la igualdad semántica. | hilo principal (sombrero) | — |
| `implementador` | implementar UN paquete de trabajo (una tarea TG-n de TASKS.md) y dejar su verificación en verde. No conversa: devuelve un informe al hilo, que verifica, marca `hecha` y commitea. | sonnet | 45 |
| `interviewer` | formular las preguntas grill-me sección por sección. Es el "motor" de descubrimiento. | hilo principal (sombrero) | — |
| `refutador` | adversario del cambio — intenta romperlo como lo intentaría el mundo real: casos borde, entradas malas, regresiones. Solo lectura; no propone features. | sonnet | 20 |
| `revisor-seguridad` | revisar un diff buscando solo lo explotable — secretos, inyección, autorización, validación de entrada, dependencias. Solo lectura. | inherit | 30 |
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
- [`software-saas.md`](domains/software-saas.md) — Extensión de perfil — SaaS para muchas empresas
- [`software.md`](domains/software.md) — Perfil de dominio — Software (sistema · app · API · web)

## Metodologías (`specfounder-v2/methodologies/`)

- [`creative-bible.md`](methodologies/creative-bible.md) — Salida — Biblia creativa (Markdown)
- [`generic-sdd.md`](methodologies/generic-sdd.md) — Adaptador de metodología — SDD genérico
- [`github-spec-kit.md`](methodologies/github-spec-kit.md) — Adaptador de metodología — GitHub Spec-Kit
- [`openspec.md`](methodologies/openspec.md) — Adaptador de metodología — OpenSpec

## Scripts (`scripts/`)

### `scripts/capacidad.py`

inventario de capacidad de verificación del proyecto destino (0 tokens).

```
capacidad.py inventario [RUTA]    lo que hay y el comando de verificación de cada cosa
capacidad.py verificar [RUTA]     SOLO el comando único sugerido para "todo verde" (o nada)
capacidad.py guardar [RUTA]       escribe el inventario en .specfounder/CAPACIDAD.md
capacidad.py --json [RUTA]
capacidad.py --self-test
```

### `scripts/clasificar_riesgo.py`

nivel de riesgo de un diff para decidir la revisión, sin modelo.

```
clasificar_riesgo.py [RUTA_DIFF]   lee el diff de RUTA_DIFF o de stdin (salida de `git diff`)
clasificar_riesgo.py --json [...]  mismo análisis, salida JSON
clasificar_riesgo.py --conservar CONF PROYECTO   pasa a .specfounder/ las reglas tuyas que haya en CONF, la
                                   copia instalada (lo hacen los instaladores antes de renovarla)
clasificar_riesgo.py --self-test
```

### `scripts/construir_plugin.py`

genera el plugin de Claude Code desde las fuentes canónicas del kit.

```
construir_plugin.py            (re)genera plugin/ desde las fuentes
construir_plugin.py --comprobar  regenera en temporal y compara: exit 1 si hay drift
construir_plugin.py --self-test
```

### `scripts/generar_referencia.py`

escribe el catálogo de specfounder-v2/REFERENCIA.md a partir del propio kit, sin modelo.

```
generar_referencia.py              reescribe el bloque generado de specfounder-v2/REFERENCIA.md
generar_referencia.py --comprobar  exit 1 si el bloque no está al día
generar_referencia.py --self-test
```

### `scripts/instalar.py`

instalador genérico de SpecFounder para hosts que NO son Claude Code, fail-closed.

```
instalar.py <ide> <proyecto> [--siempre]     ide: opencode | codex | cursor | antigravity
instalar.py <ide> <proyecto> --actualizar    sustituye un kit de una versión anterior
instalar.py <ide> --comprobar <proyecto>     ¿lo instalado sigue al día con el monolito canónico?
instalar.py --self-test
```

### `scripts/medir_sesiones.py`

costo en tokens de las sesiones de Claude Code de un proyecto.

```
medir_sesiones.py [RUTA_PROYECTO]     por defecto, el directorio actual
medir_sesiones.py --dir CARPETA       carpeta de transcripciones ya resuelta
medir_sesiones.py --self-test
```

### `scripts/observabilidad.py`

contrato opcional de observabilidad (OBSERVABILIDAD.md) con OpenTelemetry, sin modelo.

```
observabilidad.py validar [RUTA] [--borrador]   ¿el contrato está completo? (--borrador: aún sin aprobar)
observabilidad.py verificar CO-n --comando "<cmd>" --resultado "<salida>" [RUTA]   anota la evidencia
observabilidad.py cerrar [RUTA]                 ¿están probados los controles? ¿algún envío inmediato en el código?
observabilidad.py --self-test
```

### `scripts/plan.py`

planes cortos por fases (carril de sf-plan-corto), sin modelo.

```
plan.py lista [RUTA]        pasos del plan con su fase y estado
plan.py siguiente [RUTA]    el paso que toca: primer `- [ ]` de la primera fase inconclusa
plan.py estado [RUTA]       avance por fase (hechos/total)
plan.py validar [RUTA]      forma del plan: nada sin leer, ≥ 1 fase, ≥ 1 paso, sin fase vacía
plan.py --self-test
```

### `scripts/probar_instalacion.py`

prueba de extremo a extremo de los instaladores, sobre todo de install-claude-code.sh.

```
probar_instalacion.py [RAIZ]      RAIZ = copia del kit que se prueba (por defecto, este repo)
probar_instalacion.py --self-test lo mismo, sobre este repo
```

### `scripts/programa.py`

proyectos grandes: módulos, dependencias, ediciones y qué cargar en cada sesión (0 tokens).

### `scripts/riesgos.py`

matriz de riesgo opcional (RIESGOS.md): niveles, forma, evidencia y cierre, sin modelo.

```
riesgos.py calcular [RUTA]             escribe el nivel de cada riesgo y muestra la matriz ordenada por tipo
riesgos.py validar [RUTA] [--borrador] forma, exigencias por nivel y cobertura (--borrador: aún sin aprobar)
riesgos.py verificar CR-n --comando "<cmd>" --resultado "<salida>" [RUTA]   anota la evidencia de un control
riesgos.py cerrar [RUTA]               ¿está probado lo que cada nivel exige?
riesgos.py --self-test
```

### `scripts/sesion.py`

guarda, comprueba y retoma una sesión de SpecFounder (session.md + journal.md).

### `scripts/spec_html.py`

documentación HTML del spec para personas (0 tokens, un solo archivo, sin internet).

```
spec_html.py [RUTA] [--salida ARCHIVO]     por defecto, <RUTA>/docs/especificacion.html
spec_html.py --self-test
```

### `scripts/superficies.py`

SurfaceSpec: qué soporta cada IDE y qué degrada SpecFounder en él (0 tokens).

```
superficies.py mostrar [IDE]    la tabla completa, o el detalle de un IDE
superficies.py capaz IDE CAP    ¿soporta IDE esa capacidad? (exit 0 sí · 1 no · 2 desconocido)
superficies.py degradar IDE     qué pierde ese IDE y qué hace SpecFounder en su lugar
superficies.py tabla            la tabla en markdown (para SUPERFICIES.md, entre marcadores)
superficies.py --json
superficies.py --self-test
```

### `scripts/tablero.py`

Tablero vivo de SpecFounder.

```
tablero.py hook                  lee el evento del hook por stdin (solo imprime los avisos al hilo)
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

### `scripts/tareas.py`

cola de tareas y textos de issue/commit/PR a partir de TASKS.md, sin modelo.

```
tareas.py lista [RUTA]                 tabla de tareas con estado, fase y dependencias
tareas.py siguiente [TG-n] [RUTA]      paquete de la tarea: traza + el fragmento del SPEC que cubre
tareas.py lote [RUTA]                  tareas de la fase en curso que pueden ir en paralelo ya
tareas.py hecha TG-n [RUTA]            marca la tarea como hecha (edición mínima: [ ] → [x])
tareas.py validar [RUTA]               forma del TASKS.md: nada sin leer, ids, traza, prueba, dependencias, fases
tareas.py issue TG-n [RUTA]            texto del issue (plantilla issue.template.md)
tareas.py commit TG-n [RUTA] [--tipo fix]   mensaje de commit (plantilla commit.template.md)
tareas.py pr [N] [RUTA]                texto del PR/merge de la fase N (por defecto, la última con tareas hechas)
tareas.py --self-test
```

### `scripts/validar_kit.py`

consistencia del propio repo SpecFounder (determinista, sin modelo).

```
validar_kit.py [RAIZ]     por defecto, la raíz del repo
validar_kit.py --self-test
```

### `scripts/validar_preparacion.py`

gate G7: ¿el proyecto está listo para implementar? (0 tokens)

```
validar_preparacion.py [RUTA]     RUTA = proyecto, carpeta de módulo (.specfounder/modulos/<slug>) o de un
                                  plan corto (docs/planes/<slug>)
validar_preparacion.py --json [RUTA]     lo mismo en JSON, con el mismo código de salida
validar_preparacion.py --self-test
```

### `scripts/validar_spec.py`

gate G1 de SpecFounder: valida la forma y completitud del spec neutral (sin modelo).

```
validar_spec.py [RUTA]              proyecto (<ruta>/.specfounder/SPEC.draft.md + CONTEXT.draft.md si existe)
                                    o carpeta de módulo (<ruta>/SPEC.draft.md, modo programa). Sin borrador,
                                    el spec ya emitido: <ruta>/SPEC.md + CONTEXT.md
validar_spec.py --spec ARCHIVO      valida un archivo de spec concreto (p. ej. un SPEC.md ya emitido); `--spec` sobra
                                    si termina en .md
validar_spec.py --self-test
```

### `scripts/build-empezar-aqui.sh`

(sin descripción)

### `scripts/install-claude-code.sh`

(sin descripción)

<!-- generado:fin -->
