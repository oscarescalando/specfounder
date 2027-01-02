# Sistema de Prompts — SpecFounder

<!-- VERSION:START -->
**Versión actual:** `v2.9.0` (2026-12-31) — ver [CHANGELOG.md](CHANGELOG.md) · [RELEASE-NOTES.md](RELEASE-NOTES.md)
<!-- VERSION:END -->

Repositorio de **especificaciones de agentes** para Spec-Driven Development (SDD). Su objetivo es construir la **capa de fundación del spec** de cualquier proyecto —de **código** (cualquier tecnología) o **creativo** (novela, serie de imágenes, guion…)— con **igualdad semántica**: que los términos del usuario sean exactamente los que la IA asimila como propios.

> ### 🚀 ¿Cómo empiezo? Dos formas
> - **Automatizada — [INICIAR.md](INICIAR.md):** instalas los comandos una vez y luego escribes `/iniciar` (empezar/retomar), `/retomar` (continuar) o `/ayuda` (guía para usuarios) en tu herramienta (Claude Code, Cursor, Codex, OpenCode, VSCode). Sin pegar nada.
> - **Manual — [EMPEZAR-AQUI.md](EMPEZAR-AQUI.md):** copiar y pegar un prompt. Sirve en cualquier chat, incluso sin acceso a archivos (Claude.ai, ChatGPT web).
>
> ¿Dudas o pocos conocimientos? Escribe **`/ayuda`** o abre **[AYUDA.md](AYUDA.md)**: la guía paso a paso para usuarios.
>
> El resto de este README es la documentación completa.

### 🎬 Recorrido en video (3:22)

[![Reproducir el recorrido por SpecFounder](docs/video/specfounder-recorrido-play.jpg)](https://cdn.jsdelivr.net/gh/oscarescalando/specfounder@main/docs/video/specfounder-recorrido.mp4)

**[▶ Reproducir el video](https://cdn.jsdelivr.net/gh/oscarescalando/specfounder@main/docs/video/specfounder-recorrido.mp4)** · [archivo en el repositorio](docs/video/specfounder-recorrido.mp4)

Instalación, comandos, creación de un proyecto, carpetas, documentación HTML y construcción, con narración y subtítulos. Detalles en [docs/video/](docs/video/README.md).

---

## Obtener el proyecto

Clona el repositorio y entra en la carpeta:

```bash
git clone https://github.com/oscarescalando/specfounder.git
cd specfounder
```

> ¿Prefieres no usar Git? Descarga el proyecto como ZIP desde GitHub y descomprímelo. El sistema funciona igual: lo que importa es tener los archivos de `specfounder-v2/` y los comandos accesibles desde tu herramienta.

Después, instala los comandos (ver [INICIAR.md](INICIAR.md)) o usa el arranque manual ([EMPEZAR-AQUI.md](EMPEZAR-AQUI.md)).

Contiene dos generaciones del agente:

| | Qué es | Estado |
|---|---|---|
| **`SPEC-FOUNDER-AGENT.md`** | SpecFounder **v1.0** — prompt monolítico original. Atado a OpenSpec y a Claude Code. | Legacy / referencia |
| **`specfounder-v2/`** | SpecFounder **v2.0** — sistema multi-agente, multi-metodología, multi-herramienta, con **memoria persistente**. | Recomendado |

> Todo el contenido está en **español** por consistencia del repo.

---

## Qué resuelve la v2 frente a la v1

1. **Memoria persistente.** La sesión guarda su estado en `.specfounder/` tras cada respuesta. Si el aplicativo se cierra o la comunicación falla, se retoma exactamente donde quedó, con un resumen de lo realizado y **sin repetir preguntas**.
2. **Agnóstico de dominio.** No solo genera código. Eliges el propósito del spec: **software** (sistema, app, API, web) o **creativo** (novela/libro, serie de imágenes, guion de video, o cualquier otra estructura). Las 6 secciones se adaptan al dominio; el método SDD es el mismo.
3. **Agnóstico de tecnología.** En el lado código no está casado con ningún stack (no es "solo para Laravel"): sirve para cualquier lenguaje/framework.
4. **Multi-metodología.** En dominios de código eliges el destino: **OpenSpec**, **GitHub Spec-Kit** o **SDD genérico**. En dominios creativos la salida es una **Biblia** en Markdown. La entrevista es la misma; solo cambia cómo se emite el resultado.
5. **Nuevo vs existente.** Se declara explícitamente el modo; en proyectos existentes el agente **explora el material (código o manuscrito/biblia) antes de preguntar**.
6. **Multi-herramienta.** No está casado con Claude Code: hay guías para Codex, OpenCode, Cursor y Antigravity, además de un **monolito portable** que funciona en cualquier chat/CLI.
7. **Mapeo agéntico de sistemas existentes (v2.1).** En proyectos con código, `sf-map` inventaría el repo, lanza **exploradores en paralelo** por dimensión y produce un `SYSTEM-MAP.md` con **evidencia** (`archivo:línea`); las inferencias pasan por **verificación adversarial** (`sf-verify`) y la entrevista confirma **por lotes** lo ya respondido — una sesión brownfield baja de ~40 a ~12-15 turnos.
8. **Arquitectura honesta con el harness.** Lo interactivo (entrevista, visión, glosario) lo conduce el **hilo principal** con "sombreros"; los sub-agentes hacen solo el trabajo batch (explorar, verificar, emitir) — que es donde el aislamiento de contexto ahorra tokens de verdad.
9. **Ciclo completo post-handoff (v2.4).** El proyecto destino no se queda sin acompañamiento tras la emisión: `sf-plan-corto` (carril corto sin spec), `sf-implementar`/`sf-implementar-fase` (tareas TG-n con gate G7 de trazabilidad), `sf-revisar` (revisión por **riesgo real** del diff: solo los diffs ALTO pagan revisor de seguridad y refutador), `sf-documentar`, `sf-retro` y `sf-crear-regla` cierran el ciclo con aprendizaje que se instala como regla del proyecto en todos los IDEs.
10. **Multi-IDE fail-closed (v2.5).** La tabla de superficies (`scripts/superficies.py` + `integrations/SUPERFICIES.md`) declara qué soporta cada IDE — lo no declarado NO existe. El instalador genérico (`scripts/instalar.py opencode|codex|cursor|antigravity <proyecto>`) lleva a cada host solo lo que declara: kit mínimo + gates python3 siempre; comandos y regla según superficie. Modo puntero por defecto (la regla ordena LEER el monolito: ~0 tokens siempre-on) o `--siempre` incrustándolo con aviso de presupuesto. `--comprobar` detecta drift contra el monolito canónico. Y para Claude Code hay distribución como **plugin** (`plugin/`, generado y vigilado por `validar_kit`):

    ```bash
    # Instalación del plugin (probada de punta a punta en v2.5.1)
    claude plugin marketplace add <ruta-o-repo-de-specfounder>   # registra este repo como marketplace
    claude plugin install specfounder@specfounder                # comandos, 11 agentes, 27 skills, 7 hooks
    claude plugin details specfounder                            # inventario + costo always-on
    ```

---

## Arquitectura

La sesión la conduce **el hilo principal de la conversación** (una entrevista es interactiva; ningún sub-agente puede conversar con el usuario). Los sub-agentes existen solo para el trabajo **batch**, donde el contexto aislado ahorra tokens y mejora la lectura:

```
Hilo principal (coordinator — dueño del estado y del checkpoint)
│  sombreros interactivos:
│    Generador de Visión → en proyectos nuevos, construye o valida la Visión (Sección 1)
│    Entrevistador       → grill-me en rondas de hasta 4 preguntas + confirmación por lotes en brownfield
│    Glosarista          → CONTEXT/CANON canónico, detecta contradicciones al momento
│    Arquitecto/ADR      → detecta ADRs (3 criterios) y propone arquitectura
│
└─ sub-agentes batch (contexto aislado, modelo por rol):
     sf-explorer (×N en paralelo) → sf-map: leen el código por dimensiones → SYSTEM-MAP.md con evidencia
     sf-verifier                  → sf-verify: intenta refutar inferencias y contradicciones del spec
     sf-analista-riesgos          → sf-riesgos (opcional): borrador de la matriz de riesgo desde el spec emitido
     sf-emitter                   → sf-emit: compila el spec al formato literal del destino + handoff
     sf-cronista                  → sf-tablero: resume el tablero vivo para quien vuelve tras una pausa

Ciclo destino (post-handoff, en el proyecto a construir — mismo instalador):
     sf-implementador (por tarea) · sf-depurador (causa raíz, sin edición)
     sf-evaluador-calidad · sf-revisor-seguridad · sf-refutador (revisión por riesgo)
     sf-documentador (parches mínimos de docs)      ← los lanza sf-implementar/sf-revisar/sf-documentar
```

Cuando la herramienta **no** soporta sub-agentes, todo se colapsa en `specfounder-v2/monolith/specfounder-v2.monolith.md` (mismo comportamiento; la exploración corre por etapas en el propio hilo).

### Estructura del repositorio

```
.
├── INICIAR.md                         ← ▶️ arranque automatizado (instalas /iniciar, /retomar, /ayuda)
├── EMPEZAR-AQUI.md                    ← 🚀 arranque manual (copiar y pegar; se regenera desde el monolito)
├── AYUDA.md                           ← ❓ guía para usuarios (la presenta /ayuda)
├── README.md                          ← este archivo
├── CLAUDE.md                          ← guía para trabajar en este repo con Claude Code
├── SPEC-FOUNDER-AGENT.md              ← v1 (legacy)
├── scripts/
│   ├── install-claude-code.sh         ← instalador completo para Claude Code (agentes+skills+hooks)
│   ├── instalar.py                    ← instalador genérico fail-closed: opencode|codex|cursor|antigravity
│   ├── superficies.py                 ← SurfaceSpec: qué soporta cada IDE (fuente de verdad, fail-closed)
│   ├── construir_plugin.py            ← genera plugin/ (distribución Claude Code) con drift check
│   ├── capacidad.py                   ← inventario de capacidad de verificación del proyecto destino
│   ├── build-empezar-aqui.sh          ← regenera EMPEZAR-AQUI.md desde el monolito canónico
│   ├── validar_kit.py                 ← comprobaciones del kit: versión, presupuesto always-on, paridad, topes
│   ├── probar_instalacion.py          ← instala el kit en proyectos temporales y prueba allí hooks y barrera
│   ├── generar_referencia.py          ← genera el catálogo de specfounder-v2/REFERENCIA.md
│   ├── validar_spec.py                ← gate G1: valida la forma y completitud del spec, en borrador o ya emitido (0 tokens)
│   ├── validar_preparacion.py         ← gate G7: ¿listo para implementar? G1 + trazabilidad SPEC↔TASKS + nada sin decidir en la fase que toca, o la forma del plan corto
│   ├── riesgos.py                     ← matriz de riesgo opcional: niveles, forma, evidencia y cierre
│   ├── observabilidad.py              ← contrato opcional de observabilidad (OpenTelemetry): forma, evidencia y cierre
│   ├── tareas.py                      ← cola de tareas: siguiente, lote paralelo, textos de issue/commit/PR
│   ├── programa.py                    ← proyectos grandes: módulos, contratos, orden y coherencia
│   ├── spec_html.py                   ← documentación HTML para personas con el mapa de relaciones
│   ├── plan.py                        ← planes cortos por fases del carril sf-plan-corto
│   ├── clasificar_riesgo.py           ← nivel de riesgo de un diff (ALTO/MEDIO/SIN_RIESGO) según rutas-sensibles.conf
│   ├── sesion.py                      ← guarda, comprueba y retoma la sesión: escribe journal.md y session.md
│   ├── tablero.py                     ← tablero vivo de la sesión (lo alimentan los hooks) y avisos: contexto y respuesta sin guardar
│   └── medir_sesiones.py              ← costo real en tokens de las sesiones (transcripciones locales)
├── .claude-plugin/
│   └── marketplace.json               ← registra este repo como marketplace de Claude Code (plugin: ./plugin)
├── plugin/                            ← 📦 plugin de Claude Code, GENERADO (construir_plugin.py; no editar)
├── example/                           ← ejemplo completo: un SaaS de 24 módulos, su documentación y cómo se creó
├── docs/video/                        ← recorrido en video (3:22) y la composición con la que se genera
├── evals/                             ← escenarios dorados para evaluar cambios al sistema
└── specfounder-v2/
    ├── core/coordinator.md            ← núcleo de la sesión (hilo principal)
    ├── agents/                        ← sombreros: vision-generator, interviewer, glossarist, architect-adr
    │                                    sub-agentes spec: explorer, verifier, analista-riesgos, emitter, cronista
    │                                    sub-agentes ciclo destino: implementador, evaluador-calidad, revisor-seguridad,
    │                                    refutador, depurador, documentador
    ├── domains/                       ← perfiles: _spine, software (+ software-saas), novela, serie-imagenes, guion-video, _custom; riesgos/ (perfiles de la matriz)
    ├── monolith/                      ← prompt portable todo-en-uno (fuente canónica del prompt)
    ├── comandos/                      ← archivos /iniciar listos para copiar por herramienta
    ├── methodologies/                 ← openspec, github-spec-kit, generic-sdd, creative-bible (formatos literales + handoff)
    ├── skills/                        ← fundación: sf-domain, sf-vision, sf-solicitud, sf-map, sf-verify, sf-checkpoint,
    │                                    sf-resume, sf-glossary-sync, sf-programa, sf-html, sf-emit, sf-validate,
    │                                    sf-riesgos, sf-observabilidad, sf-plan, sf-drift, sf-tablero, sf-diseno
    │                                    (opcional: guía de diseño de UI y plantilla base de estilos)
    │                                    ciclo destino: sf-plan-corto, sf-implementar, sf-implementar-fase, sf-revisar,
    │                                    sf-capacidad, sf-documentar, sf-retro, sf-crear-regla
    │                                    (convención: skills/ANATOMIA.md · catálogo: REFERENCIA.md)
    ├── persistence/                   ← STATE-SCHEMA.md + templates (estado, spec, programa, módulo, plan, tareas, ADR, issue, commit, PR)
    ├── gates/                         ← barrera de commits para proyectos destino: mensajes y secretos (--con-barrera)
    ├── integrations/                  ← claude-code, codex, opencode, cursor, antigravity + SUPERFICIES.md
    │                                    (tabla generada de qué soporta cada IDE — fail-closed)
    └── RENDIMIENTO.md                 ← estrategia de eficiencia de tokens (exploración aislada + lotes + journal)
```

---

## Cómo funciona la memoria persistente (lo más importante)

En la raíz del **proyecto objetivo** (no en este repo) se crea:

```
.specfounder/
├── session.md          ← CURSOR: en qué pregunta vamos y qué sigue (pequeño, se pone al día en cada guardado)
├── journal.md          ← HISTÓRICO: una línea por decisión/evento (solo-append, nunca se condensa)
├── SPEC.draft.md       ← spec vivo (se consolida al cerrar cada sección)
├── CONTEXT.draft.md    ← glosario vivo (se actualiza al aparecer cada término)
├── SYSTEM-MAP.md       ← (modo existente) mapa del sistema con evidencia archivo:línea
├── solicitudes/        ← registro de solicitud original + normalizada (skill sf-solicitud)
├── TABLERO.md          ← (opcional, instalado) tablero vivo que alimentan los hooks, 0 tokens
├── adr/                ← ADRs borrador
├── DISENO.draft.md     ← (opcional, sf-diseno) guía de diseño de la interfaz; se emite a docs/DISENO.md
├── plantillas/         ← (opcional) tus propias plantillas; ganan a las del kit. sf-diseno deja
│                          aquí la base de estilos: tokens.css y componentes.css
├── PROGRAMA.md         ← (proyectos grandes) lo común a todos los módulos
└── modulos/<id>/       ← (proyectos grandes) contrato, spec y sesión de cada módulo
```

- **Checkpoint:** tras *cada* respuesta y *antes* de la siguiente pregunta, el agente actualiza los drafts que cambian y ejecuta una sola orden, `sesion.py guardar`. El script añade la línea al journal, pone al día `session.md` con la **"Siguiente acción" exacta** y calcula la hora y los contadores. Si algo no cuadra, no escribe nada y dice qué corregir.
- **Aviso si se olvida:** en Claude Code, si tu última respuesta no ha llegado a disco, un hook se lo recuerda al agente antes de la siguiente pregunta o al terminar el turno.
- **Resume:** al reactivarse, `sesion.py retomar` carga el cursor y la cola del journal, muestra un resumen del avance y retoma en la "Siguiente acción", sin re-preguntar. Si `session.md` se quedó atrás, lo dice para ponerlo al día primero.
- **Sin Python**, el agente hace las mismas escrituras a mano, como en las versiones anteriores.

Detalle completo del esquema y los protocolos: [`specfounder-v2/persistence/STATE-SCHEMA.md`](specfounder-v2/persistence/STATE-SCHEMA.md).

> **¿Versionar `.specfounder/` en git?** Es una decisión que el agente te pregunta al empezar: versionarlo hace que la sesión sobreviva a cambios de máquina y sea compartible en equipo (recomendado en equipos); ignorarlo deja el progreso local. Los artefactos finales (los que emite el Adaptador) sí se versionan siempre.

---

## Proyectos grandes: modo programa

Un sistema con 12 módulos relacionados, varias ediciones y planes no se levanta en una sesión ni cabe en un solo spec. Con 8 módulos o más, el agente propone el **modo programa** (skill `sf-programa`):

1. **Lo común, una sola vez** → `PROGRAMA.md`: visión, ediciones, planes, perfiles y políticas que cumplen todos los módulos. Para un SaaS que usarán muchas empresas hay un guion propio ([`software-saas.md`](specfounder-v2/domains/software-saas.md)): aislamiento de datos, sitio propio al registrarse, planes, transacciones, auditoría y observabilidad.
2. **Una sesión por módulo**, cada una con su spec y su **contrato** (`MODULO.md`: qué ofrece, qué necesita de otros, de qué datos es dueño). La sesión lee los contratos de sus dependencias, nunca sus specs: el módulo 14 cuesta lo mismo que el 2.
3. **Los scripts llevan la cuenta** (0 tokens): `programa.py estado` dice qué módulos tocan y cuáles pueden avanzar a la vez; `validar` detecta ciclos, contratos que no encajan y ediciones incompletas; `afecta <módulo>` dice a quién alcanza un cambio y `cambio` deja «por revisar» los módulos ya empezados.

**Ejemplo completo:** [`example/`](example/README.md) contiene un sistema de facturación de 24 módulos creado así, con el paso a paso, la conversación entera y la documentación que generó.

### Cómo se controla el contexto

Una conversación muy llena empieza a dar peores respuestas, y un módulo grande puede llenarla por sí solo. Por eso lo importante vive en `.specfounder/`, no en el chat, y el sistema corta antes de llegar a ese punto:

1. **Avisa** cuando la conversación se acerca al límite: deja de abrir archivos grandes.
2. **Corta** al 65 % de la ventana del modelo, con un máximo de 150.000 tokens. Guarda tu respuesta, deja escrita la ronda siguiente y te pide `/clear` y `/retomar`. Sigues en la misma pregunta.
3. **Relee el disco** si Claude Code resume la conversación por su cuenta, para no fiarse de un resumen incompleto.

Los avisos automáticos solo existen en Claude Code; en otros entornos, el agente corta tras unas 10 rondas. Tú decides: si prefieres seguir en la misma sesión, dilo. Los conectores (MCP) que no uses también ocupan espacio desde el primer mensaje: desactivarlos en el proyecto da más rondas por sesión. Para cambiar el límite, usa la variable `SPECFOUNDER_UMBRAL_CONTEXTO` (en tokens, por ejemplo `100000`).

### Documentación HTML para personas

`python3 .claude/specfounder/scripts/spec_html.py` genera `docs/especificacion.html`: un solo archivo, sin servidor ni internet, con el mapa de relaciones entre módulos, qué incluye cada edición, el glosario, las decisiones y el avance. Sale de los propios archivos del spec, así que se regenera y nunca se escribe a mano. También sirve para un spec de un solo módulo.

## Plantillas

Spec, plan, tareas, ADR, issue, commit y PR salen de [`persistence/templates/`](specfounder-v2/persistence/templates/), siempre con la misma forma. `tareas.py issue|commit TG-n` y `tareas.py pr` las rellenan desde TASKS.md sin gastar tokens. Para usar las tuyas, pon un archivo con el mismo nombre en `.specfounder/plantillas/`.

## Qué se revisa a fondo

`sf-revisar` lanza la revisión de seguridad cuando un cambio toca acceso, permisos, pagos o secretos. Si en tu proyecto hay algo más que lo merezca, decláralo en `.specfounder/rutas-sensibles.conf`; reinstalar el kit no toca ese archivo:

```
# patrón | área | nivel
src/fiscal/** | impuestos | ALTO
palabra:tarifas | precios | ALTO
palabra:session, sessions | terapias | MEDIO
```

Tus reglas se suman a [las del kit](scripts/rutas-sensibles.conf), donde se explica el formato. La que nombra lo mismo que una del kit la sustituye: en el ejemplo, las sesiones son de terapia y dejan de contar como acceso.

---

## Dominios: SDD para código y para obras creativas

SDD no es solo para programar. La metodología (entrevista grill-me, glosario/canon, igualdad semántica, checkpoint, Visión) es **universal**; lo que cambia entre dominios es **cómo se nombran las 6 secciones, qué es el glosario y cómo se emite el resultado**. SpecFounder lo resuelve con **perfiles de dominio** sobre una **espina universal** de 6 ranuras.

Lo **primero** que pregunta una sesión nueva es el dominio:

| Ranura universal | `software` | `novela` | `serie-imagenes` | `guion-video` |
|---|---|---|---|---|
| 1 Visión | Visión del producto | Premisa y tema | Concepto visual | Logline |
| 2 Actores | Usuarios | Personajes y facciones | Sujetos consistentes | Personajes y voces |
| 3 Elementos | Funcionalidades | Tramas y subtramas | Rasgos recurrentes | Beats / mensajes |
| 4 Estructura/Flujo | Flujos de usuario | Estructura narrativa | Línea de la serie | Fraccionamiento por partes |
| 5 Forma | Arquitectura | Mundo y escenarios | Guía de estilo visual | Formato y producción |
| 6 Restricciones | No funcionales | Tono, estilo, formato | Restricciones de producción | Restricciones |
| **Glosario = ** | términos del dominio | **biblia** (personajes, lugares, reglas) | model-sheet en palabras | términos recurrentes |
| **Salida** | OpenSpec / Spec-Kit / genérico | **Biblia** (`BIBLE.md`+`CANON.md`) | **Biblia** | **Biblia** |

¿Otro propósito (curso, podcast, juego, campaña…)? El perfil **`custom`** deriva las 6 ranuras al vuelo y las confirma contigo — son **infinitas posibilidades**. El glosario/canon es lo que evita **redefinir la estructura en cada pieza** (cada capítulo, imagen o parte hereda el marco fijo).

Detalle: [`specfounder-v2/domains/`](specfounder-v2/domains/) · espina universal en [`_spine.md`](specfounder-v2/domains/_spine.md) · salida creativa en [`methodologies/creative-bible.md`](specfounder-v2/methodologies/creative-bible.md) · skill [`sf-domain`](specfounder-v2/skills/sf-domain/SKILL.md).

---

## Generador de Visión (proyectos nuevos)

La Visión del producto es el **"Norte"** del proyecto. El problema: el usuario rara vez la tiene redactada con precisión y suele pedirle a una IA que actúe como experto para crearla. SpecFounder v2 integra ese paso al flujo.

Al iniciar un **proyecto nuevo**, antes de la entrevista, el agente ofrece dos caminos:

- **Construirla** — el usuario escribe libremente su idea; el agente redacta **mínimo 3 alternativas de Visión** (con ángulos distintos), explica el porqué de cada una, **recomienda una**, y deja elegir, fusionar o anexar algo extra.
- **Aportarla** — el usuario pega una Visión que ya tiene y el agente la valida para continuar.

**Lineamientos (normativa inviolable):** toda Visión responde *¿por qué existe?*, *¿qué problema resuelve?* y *¿cuál es su esencia única?*, en **máximo 2 párrafos**. Un texto más amplio no se considera una buena Visión. La Visión queda en `SPEC.draft.md` §1 y cubre la mayor parte de la Sección 1; la entrevista solo confirma lo que falte (p. ej. el usuario principal).

Detalle: [`agents/vision-generator.md`](specfounder-v2/agents/vision-generator.md) · skill [`sf-vision`](specfounder-v2/skills/sf-vision/SKILL.md).

---

## Instalación por herramienta

Cada guía indica exactamente dónde colocar los prompts:

| Herramienta | Modo | Guía |
|---|---|---|
| **Claude Code** | Hilo principal + sub-agentes batch (instalador: `./scripts/install-claude-code.sh`) | [integrations/claude-code.md](specfounder-v2/integrations/claude-code.md) |
| **Codex** | Monolito vía `AGENTS.md` | [integrations/codex.md](specfounder-v2/integrations/codex.md) |
| **OpenCode** | Multi-agente o monolito | [integrations/opencode.md](specfounder-v2/integrations/opencode.md) |
| **Cursor** | Monolito vía `.cursor/rules/` | [integrations/cursor.md](specfounder-v2/integrations/cursor.md) |
| **Antigravity** | Monolito vía reglas del workspace | [integrations/antigravity.md](specfounder-v2/integrations/antigravity.md) |
| **Cualquier chat/CLI** | Pega el [monolito](specfounder-v2/monolith/specfounder-v2.monolith.md) como system prompt | — |

---

## Pasos de uso (flujo completo)

1. **Instala** SpecFounder v2 en tu herramienta (tabla de arriba). Atajos: [INICIAR.md](INICIAR.md) (comando `/iniciar`) o [EMPEZAR-AQUI.md](EMPEZAR-AQUI.md) (copiar y pegar).
2. **Activa** el agente en la raíz del proyecto a especificar (`/iniciar`, o pegando el prompt del monolito).
3. **Responde la selección inicial** (una pregunta a la vez):
   - **Dominio:** código o creativo, y el subtipo (software · novela · serie-imagenes · guion-video · custom).
   - **Metodología** (solo si es código): OpenSpec · Spec-Kit · SDD genérico.
   - **Modo:** proyecto nuevo · **nuevo con material** (ya tienes escrito qué construir — p. ej. un microservicio con sus APIs documentadas; `sf-brief` lo organiza y solo pregunta lo que falte) · existente · re-spec parcial · glosario urgente.
   - **Git** (solo si el proyecto es un repositorio): versionar `.specfounder/` o ignorarla.
   - Después, el agente ofrece registrar tu **solicitud original** (`sf-solicitud`): tu texto queda intocable, el prompt normalizado se aprueba contigo antes de seguir — trazabilidad entre lo que pediste y lo que el spec dice. La entrevista corre en **rondas** (hasta 4 preguntas respondibles con recomendación; las aprobaciones van solas) y cada fase cierra sesión con la siguiente acción exacta (**corte por fase**).
4. *(Proyecto existente)* el agente **mapea el material** con `sf-map`: inventario + exploradores en paralelo → `SYSTEM-MAP.md` con evidencia; las inferencias pasan por `sf-verify`. En la entrevista, cada sección arranca **confirmando por lotes** lo ya respondido.
5. *(Proyecto nuevo)* el agente lanza el **Generador de Visión**: eliges entre construir la Visión (3+ alternativas + recomendación) o aportar la tuya. La Visión final (≤ 2 párrafos) fija la Sección 1.
6. **Entrevista grill-me** por las secciones restantes (con el vocabulario del dominio). Rondas de hasta 4 preguntas, siempre con recomendación. Captura además **criterios de éxito medibles**, **fuera de alcance** y **prioridades P1/P2/P3**. El glosario/canon y las decisiones irreversibles se construyen en paralelo.
7. **Si se corta la sesión:** vuelve a activar el agente (o usa la skill `sf-resume`). Verás el resumen y continuarás donde quedaste.
8. **Cierre:** `validar_spec.py` comprueba que no falte nada, `sf-verify` busca contradicciones y, al final, tú revisas y apruebas SPEC/Biblia + glosario + decisiones. Se emite justo lo que apruebas.
9. **Emisión:** el Adaptador genera los artefactos con el **formato literal** del destino, `sf-validate` los comprueba (incluye `openspec validate` si aplica) y entrega el **handoff** con el siguiente paso concreto (`/speckit.plan`, `/opsx:propose`, o `sf-plan` en SDD genérico).
10. **Construcción en el destino (opcional, v2.4):** si el destino no tiene herramienta propia, el mismo kit acompaña la construcción: `sf-implementar`/`sf-implementar-fase` ejecutan TASKS.md tarea a tarea (gate G7 de trazabilidad primero, un commit por tarea), `sf-revisar` revisa según el riesgo del diff, `sf-documentar` pone los docs al día por fase, y `sf-retro` + `sf-crear-regla` convierten lo aprendido en reglas del proyecto. Para cambios chicos sin spec completo: `sf-plan-corto`.

### Cómo retomar tras una caída (resumen)

```
Escribes /retomar  (o reactivas el agente / usas la skill sf-resume)
   → detecta .specfounder/session.md
   → muestra: progreso por sección, glosario, ADRs, última decisión, ramas abiertas
   → "▶️ Retomo aquí (S2.Q3): ¿…?", con la pregunta exacta que quedó pendiente
   → continúas sin repetir nada
```

---

## Las 6 secciones del SPEC

1. **Visión** — qué es, para quién, qué problema resuelve, **criterios de éxito medibles**, **fuera de alcance** y supuestos.
2. **Usuarios** — roles concretos con acciones concretas.
3. **Funcionalidades** — comportamiento observable por módulo, con **prioridad P1/P2/P3** (P1 = MVP).
4. **Flujos** — pasos exactos, happy path + error path (materia prima de los escenarios Given/When/Then del destino).
5. **Arquitectura** — estructura técnica (decisiones grandes → ADR).
6. **No Funcionales** — concurrencia, seguridad, offline, i18n, SLAs, hosting.

**CONTEXT.md** (glosario / canon) y las **decisiones irreversibles** (ADRs) se construyen en paralelo. Una decisión se registra solo si es *difícil de revertir*, *sorprendente sin contexto* y tiene un *trade-off real*. En dominios creativos, las 6 secciones cambian de nombre (ver tabla de [Dominios](#dominios-sdd-para-código-y-para-obras-creativas)).

---

## Ejemplo A — sesión del Generador de Visión

*Dominio: software · proyecto nuevo · ruta "construir la Visión".*

```
🧑 Usuario: Quiero una app para que equipos pequeños registren sus gastos
            compartidos y sepan quién le debe a quién.

🤖 SpecFounder (Generador de Visión):
Cuéntame tu idea con tus palabras: ¿qué te molesta hoy de cómo se hace,
y para quién es? No te preocupes por la forma, yo la redacto.

🧑 Usuario: Los grupos usan hojas de cálculo y se vuelve un lío; nadie
            sabe el saldo real y siempre hay discusiones al cerrar cuentas.

🤖 SpecFounder: Tengo 3 alternativas de Visión (máx. 2 párrafos cada una):

  Alternativa 1 — centrada en el problema
  "Saldar cuentas entre amigos hoy depende de hojas de cálculo frágiles y
  de la memoria de cada quien, lo que genera saldos opacos y discusiones.
  [Producto] reemplaza ese caos por un registro compartido en tiempo real
  donde cada gasto queda claro y el saldo de quién-debe-a-quién es siempre
  exacto y visible para todo el grupo."
  _Por qué esta_: ataca directo el dolor (opacidad y fricción social).

  Alternativa 2 — centrada en el usuario/impacto
  "[Producto] le da a los grupos pequeños la tranquilidad de gastar juntos
  sin llevar la cuenta mentalmente: registra el gasto en segundos y olvídate;
  el saldo se calcula solo. Menos planillas, menos discusiones, más confianza."
  _Por qué esta_: vende el beneficio emocional (tranquilidad), no la mecánica.

  Alternativa 3 — centrada en la esencia diferenciadora
  "A diferencia de las hojas de cálculo y las apps bancarias, [Producto] se
  enfoca en una sola cosa hecha impecable: el saldo neto de un grupo, siempre
  correcto y en tiempo real, con la mínima fricción para registrar un gasto."
  _Por qué esta_: posiciona el foco como ventaja frente a alternativas.

Mi recomendación: la 1 — nombra el problema y la esencia (saldo exacto y
visible), que es lo que más repetiste.

¿Cuál eliges (1, 2, 3), combino alguna, o quieres anexar algo extra?

🧑 Usuario: La 1, pero añade que funciona aunque no todos tengan la app.

🤖 SpecFounder: Visión final (guardada en SPEC.draft.md §1):
"Saldar cuentas entre amigos hoy depende de hojas de cálculo frágiles…
…exacto y visible para todo el grupo, incluso cuando no todos los miembros
usan la app (se les puede incluir como participantes sin cuenta)."
✅ Cumple la normativa (2 párrafos, responde por qué/problema/esencia).
Checkpoint hecho. Continúo con la Sección 2 (Usuarios). ¿Listo?
```

---

## Ejemplo B — sesión end-to-end (resumen)

*Dominio: software · OpenSpec · proyecto nuevo. Se muestran turnos clave; cada `↳` es un checkpoint en `.specfounder/`.*

```
1. Dominio        → "Código → software"                         ↳ domain=software
2. Metodología    → "OpenSpec"                                  ↳ methodology=openspec
3. Modo           → "Nuevo"                                     ↳ phase=vision
4. Visión         → (Ejemplo A) → Visión fijada                 ↳ s1=completa, vision_mode=generada

5. Sección 2 (Usuarios)
   🤖 ¿Cuántos tipos de usuario distintos hay?
      Mi recomendación: 2 — Miembro y Organizador del grupo.
   🧑 Sí, esos dos.                                             ↳ S2.Q1 ✅
   🤖 Capté el término "grupo". ¿Es lo mismo que "organización"?
   🧑 Es lo mismo. Usemos "grupo".                              ↳ CANON: Grupo (_Evitar_: organización)
   … (resto de S2) …                                           ↳ s2=completa

6. Sección 3 (Funcionalidades) … 4 (Flujos) … 5 (Arquitectura)
   🤖 ¿Backend propio o servicio externo?
      Mi recomendación: BaaS (p. ej. Supabase) para llegar a v1 rápido.
   🧑 De acuerdo.                                               ↳ ADR-0001 (difícil de revertir)
   … 6 (No Funcionales) …                                      ↳ s3..s6=completa

7. — se cae la sesión / cierro el editor —
   🔄 Reactivo el agente:
      "Sesión recuperada — App de gastos (OpenSpec · nuevo).
       ✅ Secciones 1–5 · ⏳ Sección 6 en curso · CANON: 6 términos · 1 ADR.
       ▶️ Retomo aquí (S6.Q3): ¿Debe funcionar offline?"
   🧑 Sí, lectura offline.                                      ↳ s6=completa

8. Cierre → muestra SPEC + CANON + ADR para revisión.
9. Emisión (OpenSpec):
   openspec/project.md   (visión + glosario + stack)
   openspec/specs/…      (capabilities por módulo)
   openspec/changes/…    (primer cambio propuesto)
   + bloque de handoff.                                         ↳ phase=emitido
```

> Para un dominio creativo el flujo es idéntico, pero el paso 1 sería "Creativo → novela", no se pregunta metodología, las secciones usan vocabulario narrativo, y el paso 9 emite `BIBLE.md` + `CANON.md` en lugar de `openspec/`.

---

## Rendimiento y costo de tokens

SpecFounder es eficiente por diseño, con tres palancas en orden de impacto (detalle en [`specfounder-v2/RENDIMIENTO.md`](specfounder-v2/RENDIMIENTO.md)):

- **Exploración en contexto aislado** — en modo existente, el código crudo lo leen los exploradores de `sf-map` en sus propias ventanas; al hilo de la entrevista solo llega el `SYSTEM-MAP.md` destilado. Sin esto, cada archivo leído se re-procesaría en los ~40 turnos siguientes: es el mayor ahorro del sistema.
- **Confirmación por lotes** — menos turnos: en brownfield, cada sección arranca con UN turno que confirma lo mapeado (con evidencia) en vez de re-preguntarlo. De ~40 turnos a ~12-15.
- **Rondas de entrevista** — menos turnos también en greenfield: hasta 4 preguntas respondibles por turno, cada una con recomendación; las aprobaciones van solas. Medido en el derivado de este sistema: 3-4× menos turnos de entrevista.
- **Control del contexto** — en Claude Code, los hooks miden la conversación en cada respuesta: avisan cuando queda poco margen y mandan cortar al 65 % de la ventana (máximo 150k tokens). Ver «Cómo se controla el contexto».
- **Checkpoint estructuralmente barato** — una sola orden por ronda: el modelo escribe lo que ha pasado y lo que toca, y `sesion.py` se encarga de `journal.md` y `session.md`. `SPEC.draft.md` se consolida por sección. Barato por diseño, no por pedirle al modelo que "edite con cuidado".

**Quién hace cada cosa** (detalle en RENDIMIENTO.md §6):

| Quién | Qué hace |
|---|---|
| Scripts (0 tokens) | guardar la sesión, validar, llevar tareas y módulos, rellenar plantillas, generar el HTML |
| `haiku` | emitir artefactos, documentación, resumen del tablero, `/ayuda` |
| `sonnet` | explorar código, implementar, depurar, intentar romper cambios |
| El modelo de tu sesión (el más fuerte) | entrevista, arquitectura, contradicciones, calidad y seguridad |

Lo que **nunca** se sacrifica por eficiencia: rondas con solo preguntas ya respondibles y aprobaciones siempre solas, checkpoint antes de cada ronda, igualdad semántica, evidencia en el mapa, Visión ≤ 2 párrafos y los 3 criterios de ADR.

---

## Reglas inviolables (heredadas de v1, ampliadas)

- **Rondas de hasta 4 preguntas de descubrimiento** ya respondibles, cada una con recomendación; la que dependa de otra espera a la ronda siguiente. Las **aprobaciones van SIEMPRE solas** en su turno (gates, solicitud, Visión, revisión final); el lote `S{n}.LOTE` con lo ya sabido va junto a la primera ronda.
- **Corte por fase o por contexto:** la sesión se cierra al acabar cada fase, o antes si el contexto llega al corte, con la "Siguiente acción" exacta en `session.md`.
- No avanzar de sección con ramas abiertas.
- No inventar decisiones técnicas: siempre recomendación + confirmación.
- No usar lenguaje del usuario sin verificarlo contra el glosario.
- Ante contradicción, detenerse y resolverla.
- CONTEXT es un glosario **puro** (sin implementación ni decisiones técnicas).
- **Nunca formular una pregunta sin checkpoint del turno anterior.**
- **Nunca asumir dominio, metodología ni modo:** se eligen al inicio o se leen del `session.md` al retomar.
- **Toda afirmación tomada del material existente lleva evidencia** (`archivo:línea`); sin evidencia es `[inferido]` y se verifica o se pregunta.

---

## Migración desde v1

El spec de v1 (`SPEC.md` + `CONTEXT.md`) equivale a la salida del adaptador **SDD genérico** de v2. Para migrarlo a OpenSpec o Spec-Kit, ejecuta una sesión en modo **re-spec parcial** eligiendo la nueva metodología; el Adaptador reestructura sin reescribir el contenido.

---

## Versionado y releases

El proyecto sigue [SemVer](https://semver.org/lang/es/) y documenta cada versión en [CHANGELOG.md](CHANGELOG.md) (histórico, más reciente arriba) y [RELEASE-NOTES.md](RELEASE-NOTES.md) (última versión). La versión vigente se muestra al inicio de este README.

Cada versión se etiqueta con un tag (`vX.Y.Z`) y agrupa los cambios por tipo de [Conventional Commit](https://www.conventionalcommits.org/) (`feat`, `fix`, `docs`, `refactor`, `perf`, `chore`…). Para que las entradas salgan limpias, escribe los commits en ese formato (`tipo: descripción`).

---

## Licencia

Publicado bajo la **Licencia MIT** — uso libre (usar, modificar, distribuir, incluso comercial) siempre que se **conserve el aviso de copyright y la atribución al autor**. Ver [LICENSE](LICENSE).

© 2026 Ing. Oscar Lobo
