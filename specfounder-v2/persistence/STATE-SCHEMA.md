# STATE-SCHEMA — Memoria persistente de SpecFounder v2

> Este documento define **cómo SpecFounder v2 sobrevive a caídas**. Es el cimiento que referencian el `coordinator`, el `monolith` y las skills `sf-checkpoint` / `sf-resume`. Consúltalo solo ante una duda de formato: el flujo normal no necesita cargarlo.

---

## Por qué existe

En v1 toda la entrevista vivía en el contexto de la conversación. Si el aplicativo se cerraba, la red fallaba o el contexto se truncaba, **se perdía todo el progreso**. v2 persiste el estado en disco tras cada respuesta, de modo que cualquier sesión puede retomarse exactamente donde quedó, sin re-preguntar lo ya respondido.

El estado se divide en **cursor** (pequeño, se reescribe) y **journal** (histórico, solo-append). Son dos escrituras por respuesta y, hechas a mano, la segunda se olvida: el journal crece, `session.md` se queda atrás y al volver se pregunta lo ya respondido. Por eso las hace un script en una sola orden, `sesion.py guardar`, que además pone la hora y los contadores y no escribe nada si algo no cuadra.

---

## El directorio `.specfounder/`

Se crea en la **raíz del proyecto objetivo** (no en este repo). Es la única fuente de verdad del progreso de una sesión.

```
.specfounder/
├── session.md            # CURSOR: en qué punto exacto está la sesión. Pequeño; se pone al día en cada guardado.
├── journal.md            # HISTÓRICO: log de decisiones, contradicciones y notas. SOLO-APPEND, nunca se edita ni condensa.
├── SPEC.draft.md         # Spec vivo (6 secciones); cada una se escribe al CERRARLA, antes de darla por completa
├── CONTEXT.draft.md      # Glosario/canon vivo; se actualiza al aparecer cada término
├── SYSTEM-MAP.md         # (solo modo existente/re-spec) mapa del sistema con evidencia, generado por sf-map
├── solicitudes/          # registros de solicitud original + normalizada (skill sf-solicitud)
├── RIESGOS.md            # (opcional) controles CR-n, si se aplicó la matriz de riesgo
├── OBSERVABILIDAD.md     # (opcional) controles CO-n, si se aplicó la observabilidad
├── adr/
│   └── 0001-slug.md      # ADRs borrador (solo si aplican los 3 criterios)
├── DISENO.draft.md       # (opcional, skill sf-diseno) guía de diseño: tokens, layout, componentes y mapa de pantallas; al aprobarse se emite a docs/DISENO.md
├── plantillas/           # (opcional) plantillas propias del proyecto; ganan a las del kit. sf-diseno deja aquí tokens.css y componentes.css
├── rutas-sensibles.conf  # (opcional) reglas de riesgo del proyecto para sf-revisar; se suman a las del kit
├── PROGRAMA.md           # (solo proyectos grandes) lo común + índice de módulos generado
└── modulos/<id>/         # (solo proyectos grandes) MODULO.md + session, journal, SPEC.draft y TASKS del módulo
```

**Separación de responsabilidades:**
- `session.md` responde *"¿dónde estamos y qué toca ahora?"* — es lo primero que se lee al retomar.
- `journal.md` responde *"¿qué se decidió y en qué orden?"* — es la memoria completa; como es solo-append, nunca pierde historial y añadirle una línea cuesta casi nada.
- Los drafts contienen el **contenido**; el `SYSTEM-MAP.md` contiene lo que el código ya respondió, con **evidencia** (`archivo:línea`).

> **¿Versionar `.specfounder/` en git?** Es una decisión del usuario, no un default. Si el proyecto es un repositorio, es la última de la selección: **(a)** versionarlo — la sesión sobrevive a cambios de máquina y puede compartirse con el equipo (recomendado en equipos); **(b)** ignorarlo (`.gitignore`) — el progreso es local y solo se versionan los artefactos finales que emite el adaptador. La elección va en el journal: `SEL · specfounder_git=versionar` (o `ignorar`).

---

## Esquema de `session.md` (el cursor)

Markdown con **frontmatter YAML** + un cuerpo mínimo. Se eligió markdown sobre JSON por portabilidad entre herramientas, fiabilidad de los LLM al leer/escribir, y porque un humano puede abrirlo y entender el progreso de un vistazo. **Debe mantenerse pequeño (~25-35 líneas, sin contar la ronda pendiente, que va literal):** es lo primero que se lee al volver.

```markdown
---
spec_founder_version: "X.Y.Z"  # la del kit que creó la sesión
session_id: "2026-07-09-mi-proyecto"
created_at: "2026-07-09T10:00:00Z"
updated_at: "2026-07-09T10:42:00Z"   # del último guardado, en UTC
domain: "software"             # software | novela | serie-imagenes | guion-video | custom
methodology: "openspec"        # openspec | github-spec-kit | generic-sdd | creative-bible (SIEMPRE presente; en dominios creativos es creative-bible)
project_mode: "existente"      # nuevo | nuevo-con-material | existente | re-spec-parcial | glosario-urgente
scope: "proyecto"              # proyecto | programa (raíz de un proyecto grande) | modulo
project_name: "Mi Proyecto"
project_root: "."              # siempre "." (la carpeta que contiene .specfounder/); nunca la ruta del equipo: puede ir a git
phase: "entrevista"            # seleccion | exploracion | vision | entrevista | cierre | emitido
vision_mode: "generada"        # generada | aportada | derivada (desde material, sf-brief) | "" si aún no se definió
current_section: 2             # 1..6  (0 = aún en selección)
current_question_id: "S2.Q4"   # id estable de la pregunta en curso
sections:                       # claves fijas s1..s6 (ranuras universales); su ETIQUETA depende del perfil de dominio
  s1_vision:        "completa"   # pendiente | en_curso | completa
  s2_actores:       "en_curso"
  s3_elementos:     "pendiente"
  s4_estructura:    "pendiente"
  s5_forma:         "pendiente"
  s6_restricciones: "pendiente"
glossary_terms: 7              # términos de CONTEXT.draft.md; lo cuenta el script
adr_count: 1                   # archivos de adr/; también
riesgo: ""                      # "" sin preguntar | si | no (bloque opcional, tras emitir)
observabilidad: ""              # "" sin preguntar | si | no
---

# Sesión: Mi Proyecto

## Siguiente acción (lo PRIMERO que se lee al retomar)
> Formular S2.Q4: "¿Existe un usuario anónimo no autenticado con acciones propias?
> Mi recomendación: sí, al menos lectura pública del catálogo."

## Ramas abiertas (deben cerrarse antes de avanzar de sección)
- [ ] S2: confirmar si "Operador" y "Supervisor" son roles distintos o el mismo con permisos.
```

**Todo lo demás** (log de decisiones, contradicciones resueltas, notas de retomada) vive en `journal.md`, no aquí. Una sesión de la v2.0 lo lleva dentro de `session.md` y no tiene `journal.md`: el primer `sesion.py guardar` lo pasa al journal tal cual.

### Campos obligatorios del frontmatter
`domain`, `methodology`, `project_mode`, `phase`, `current_section`, `current_question_id`, `sections.*`, `updated_at`. Sin estos, el resume no es fiable: `sesion.py comprobar` lo dice, y también si `session.md` se ha quedado atrás respecto al journal. En dominios creativos, `methodology` es siempre `creative-bible` (no se pregunta; se fija al elegir el dominio).

### Bloques opcionales: `riesgo` y `observabilidad`
Se preguntan solo en dominios de código, después de emitir y solo si su skill está instalada.

| Valor | Significado | Qué exige G7 |
|---|---|---|
| `""` o ausente | no se ha preguntado (también en sesiones antiguas) | nada |
| `"no"` | el usuario decidió no aplicarlo | nada |
| `"si"` | se aplica | que exista su documento y que cada control tenga una tarea |

- Documentos: `RIESGOS.md` (controles `CR-n`) y `OBSERVABILIDAD.md` (controles `CO-n`), en `.specfounder/` o en la carpeta del módulo. Cada control es una línea `- **CR-1:** qué se exige`. Solo lleva id lo que hay que construir. `RIESGOS.md` sigue `templates/riesgos.template.md`: nivel y evidencia los escribe `riesgos.py`; la aprobación y lo aceptado, solo con la palabra del usuario. `OBSERVABILIDAD.md` sigue `templates/observabilidad.template.md`, con las mismas reglas y `observabilidad.py`.
- La decisión vale para lo que se acaba de definir. Una funcionalidad nueva vuelve a `""` al emitirse y se pregunta otra vez; los ids ya usados no se reutilizan.

### IDs de pregunta estables
Formato `S{sección}.Q{n}` (p. ej. `S4.Q2`). Las preguntas adaptativas (no del guion base) se numeran `S{sección}.Qa{n}` (`a` = ad-hoc). El turno que abre una sección con la **confirmación por lotes** (modos existente y programa) usa el id `S{sección}.LOTE` e incluye la primera ronda: sus respuestas van en la misma línea del journal, y la siguiente ronda es `S{sección}.R2`. Las rondas que nacen de la verificación final usan `CIERRE.R{m}`. Las **rondas grill-me** (hasta 4 preguntas respondibles) usan el id `S{sección}.R{m}`; `current_question_id` apunta a la ronda en curso (`S2.R1`) o a la pregunta/gate solitaria (`S2.Q3`).

---

## Esquema de `journal.md` (el histórico, solo-append)

Una línea por evento, con timestamp e id. **Nunca se edita, reordena ni condensa**: solo se añade al final. Es la fuente para reconstruir cualquier cosa que el cursor no diga.

```markdown
# Journal — Mi Proyecto
<!-- SOLO-APPEND: añadir líneas al final; nunca editar ni borrar las existentes. -->

- 2026-07-09T10:05:00Z · SEL · domain=software · methodology=openspec · mode=existente · specfounder_git=versionar
- 2026-07-09T10:08:00Z · MAP · sf-map: 4 exploradores · 23 afirmaciones (14 confirmadas, 6 inferidas, 3 ausentes) → SYSTEM-MAP.md
- 2026-07-09T10:15:00Z · S2.LOTE ✅ · roles confirmados desde código: Administrador, Operador, Cliente (corrigió: "Supervisor" no existe)
- 2026-07-09T10:20:00Z · S2.Q3 ✅ · acciones solo-admin: gestionar usuarios y tarifas. Recomendación aceptada.
- 2026-07-09T10:24:00Z · CANON · "Grupo" canonizado (_Evitar_: organización, cuenta) — contradicción resuelta con el usuario
- 2026-07-09T10:31:00Z · ADR-0001 · BaaS (Supabase) para v1 — difícil de revertir, trade-off validado
- 2026-07-09T10:40:00Z · NOTA · el usuario quiere revisar la Sección 4 con su socio antes de cerrar
```

Prefijos de evento: `SEL` (selección; el dominio, la metodología y el modo van además en su campo de `session.md`) · `SOL` (solicitud registrada/aprobada, skill sf-solicitud) · `MAP` (exploración/mapeo) · `S{n}.R{m}` (ronda grill-me: hasta 4 preguntas con sus respuestas resumidas) · `S{n}.Q{m} ✅/❌` (decisión individual: recomendación aceptada/rechazada) · `S{n}.LOTE` (confirmación por lotes) · `CIERRE.R{m}` (ronda de la verificación final) · `CANON` (término/contradicción) · `ADR-NNNN` · `EMIT` (artefactos emitidos y rutas) · `CORTE` (cierre de sesión por fase, con la siguiente acción) · `NOTA` (libre).

---

## Modo programa (proyectos grandes)

Lo conduce la skill `sf-programa` y lo calcula `programa.py`.

| Archivo | Qué guarda | Quién lo escribe |
|---|---|---|
| `PROGRAMA.md` (≤ 150 líneas) | visión, criterios de éxito, ediciones, planes, perfiles, políticas transversales `T-n` y arquitectura común | la sesión del programa |
| índice de módulos, dentro de `PROGRAMA.md` | tabla entre `<!-- modulos:inicio -->` y `<!-- modulos:fin -->` | `programa.py indice`; nunca a mano |
| `modulos/<id>/MODULO.md` (≤ 60 líneas) | contrato público: resumen, `Expone`, `Consume`, `Entidades` | la sesión del módulo |
| `modulos/<id>/session.md`, `journal.md`, `SPEC.draft.md`, `TASKS.md` | lo mismo que en un proyecto normal, solo de ese módulo | la sesión del módulo |
| `modulos/<id>/REVISAR.md` | cambios comunes o de contrato que ese módulo ya empezado aún no refleja; si existe, está «por revisar» | `programa.py cambio`; lo borra `programa.py revisado` |
| `CONTEXT.draft.md`, `adr/`, en `.specfounder/` | glosario y decisiones de TODOS los módulos | cualquiera, al momento |

- El **estado** de un módulo (pendiente · en curso · especificado · en construcción · construido) no se guarda: se deduce de su `session.md` y su `TASKS.md`. Así no puede quedar desactualizado.
- La raíz no apunta a ningún "módulo activo": varias personas pueden trabajar a la vez en módulos distintos.
- El `session.md` de la raíz lleva `scope: programa` y solo gobierna la definición de lo común; al cerrarla queda en `phase: emitido` y Siguiente acción «elegir módulo». Para retomar un módulo manda su propio `session.md`.

---

## Protocolo de CHECKPOINT (regla inviolable del núcleo)

Tras **cada** respuesta del usuario, y **antes** de formular la siguiente ronda (o pregunta/gate solitaria), en este orden:

1. **Drafts según el tipo de dato**:
   - `CONTEXT.draft.md` (`templates/context.template.md`): **inmediato** si apareció o cambió un término (la igualdad semántica no espera). Como mínimo, uno por cada módulo, rol y objeto que el usuario nombre.
   - `adr/NNNN-*.md` (`templates/adr.template.md`): **inmediato** si se confirmó una decisión que cumple los 3 criterios.
   - `SPEC.draft.md` (`templates/spec.template.md`; sus títulos son los que busca `validar_spec.py`): se **consolida al cerrar cada sección**, antes de darla por `completa` (un solo volcado por sección). Turno a turno, la respuesta ya quedó en el journal — si la sesión cae a mitad de sección, el resume reconstruye la sección en curso desde el journal.
2. **`sesion.py guardar`**, con lo que ha pasado y lo que toca:

```bash
python3 .claude/specfounder/scripts/sesion.py guardar <<'SESION'
evento: S2.Q3 ✅ · acciones solo-admin: gestionar usuarios y tarifas
current_question_id: S2.Q4

## Siguiente acción
<la ronda entera, tal como la verá el usuario: preguntas, opciones y tu recomendación>

## Ramas abiertas
- [ ] <lo que queda por cerrar>
SESION
```

   - Con otro instalador, el script está en `.specfounder/scripts/`. En la sesión de un módulo, `guardar --modulo <id>`.
   - Cada `evento:` es una línea del journal, sin fecha. De `session.md` se nombran solo los campos que cambian (`phase: cierre`, `s2_actores: completa`); los demás se conservan. La sección de la pregunta pendiente sigue `en_curso` hasta que se responda. Las ramas, solo si cambian.
   - Al empezar `vision` o `entrevista`, dice «Abre ya» y las guías de esa fase: se leen antes de preguntar.
   - Escribe primero el journal y después `session.md`: si algo se corta en medio, se nota al retomar. Repetir la orden no duplica la línea.
   - Con `✗` no se ha escrito nada: dice qué falta (la siguiente acción, o que esta pregunte algo en vez de contar lo que harás; un id ya respondido; un valor que no existe) y se repite corregida. Con `aviso` sí se ha guardado, pero algo quedó a medias y se resuelve antes de preguntar: la ronda no va literal (repite la orden con ella entera), una pregunta o una aprobación no lleva tu recomendación, una elección no está en su campo, el glosario sigue vacío, el borrador no tiene lo que se da por cerrado, o lo decidido cambia un spec ya emitido.
   - **Sin el script** (no hay python3, o la terminal no admite `<<`): las dos escrituras a mano, en ese mismo orden.
3. **Recién entonces** formular la siguiente ronda o pregunta al usuario.

> Si el agente formula una ronda o pregunta sin haber persistido el turno anterior, está violando el protocolo. El checkpoint es atómico respecto a la ronda: primero se persiste, luego se pregunta.

**El aviso** (Claude Code, `tablero.py hook`): si la última respuesta del usuario no ha llegado a disco, el hilo recibe un mensaje `[SpecFounder]` antes de abrir otra consulta o al terminar el turno; si no es seguro que falte algo, junto con la respuesta siguiente. Solo en la conversación que lleva la entrevista, y una vez por descuido.

---

## Protocolo de CORTE POR FASE

Al cerrar una fase (`seleccion` · `exploracion` · `vision` · `entrevista` —cada sección completa también permite corte— · `cierre` · `emitido`), o en **cualquier ronda** si el contexto llega al corte, la sesión **se cierra de verdad**:

1. Checkpoint normal (journal con prefijo `CORTE`, drafts al día).
2. `session.md` con la **"Siguiente acción" como el paso exacto de la sesión siguiente** (p. ej. "Ejecutar sf-map sobre este repo" o, en la entrevista, la ronda S3.R1 entera) — el resume de la nueva sesión la lee y arranca sin re-preguntar.
3. Resumen al usuario de lo realizado + indicación explícita de continuar en una sesión limpia (`/clear` y `/retomar`). **Nunca** se ofrece "seguimos aquí": el 80% del costo de tokens se pagó históricamente en turnos con contexto saturado.
4. **Control del contexto** (Claude Code, `tablero.py hook`): el corte es el 65 % de la ventana del modelo, con tope en 150k tokens (130k en una ventana de 200k). Se ajusta con `SPECFOUNDER_UMBRAL_CONTEXTO`.
   - Al 75 % del corte, un aviso: seguir con la entrevista sin abrir archivos grandes. No es motivo para cortar, salvo al acabar una fase o antes del cierre.
   - Al llegar al corte: guardar la respuesta, dejar escrita la ronda siguiente y cortar en ese turno. En otros entornos, tras ~10 rondas.
5. **Tras una compactación** automática, el resumen no es fuente de verdad: se releen `session.md` y las últimas 15 líneas de `journal.md` (`sesion.py retomar`). Lo que solo esté en el resumen se confirma con el usuario.

### Excepción — chat puro (sin acceso a archivos)
No hay archivos que escribir: reimprime el **cursor** (equivalente a `session.md`) como bloque de texto tras cada turno y pide al usuario que lo guarde. Cada ~5 turnos, reimprime también el journal acumulado. Avisa de esta limitación al inicio.

---

## Protocolo de RESUME (al activarse el agente)

1. **Detectar**: ¿existe `.specfounder/session.md` en la raíz del proyecto?
   - **No existe** → sesión nueva. Ir a la fase de selección del `coordinator`.
   - **Sí existe** → continuar abajo.
   - **Existe `PROGRAMA.md`** → `programa.py estado`, elegir módulo (si solo hay uno en curso, ese), y aplicar lo que sigue a su carpeta.
2. **Cargar estado**: `sesion.py retomar` (`--modulo <id>` para un módulo) trae el resumen, la siguiente acción literal y las **últimas 15 entradas** del journal (no todo: puede ser largo). Después, `CONTEXT.draft.md` y el rol de la fase (Generador de Visión, o Entrevistador y Glosarista); `SPEC.draft.md` y `SYSTEM-MAP.md`, solo si la fase lo requiere. Sin el script, se leen los archivos y se compone el resumen a mano.
3. **Si marca `⚠`**, `session.md` no cuenta todo lo que pasó: se pone al día con lo que dice el journal antes de preguntar nada.
4. **Mostrar el resumen de retomada** al usuario, sin re-preguntar nada.
5. **Retomar**: en el mismo turno, formular la pregunta exacta de "Siguiente acción". No se repite ninguna pregunta cuyo id ya aparezca en el journal.

### Resumen de retomada — formato visible al usuario
```
🔄 Sesión recuperada — "Mi Proyecto" (software · openspec · existente)
Progreso:
  ✅ Sección 1 · Visión del Producto
  ⏳ Sección 2 · Usuarios y Casos de Uso
  ⬜ Sección 3 · Funcionalidades por Módulo
  ⬜ Sección 4 · Flujos de Usuario
  ⬜ Sección 5 · Arquitectura
  ⬜ Sección 6 · Requisitos No Funcionales
Glosario: 7 términos · ADRs: 1
Última decisión: ADR-0001 · BaaS (Supabase) para v1 — difícil de revertir, trade-off validado
Ramas abiertas:
- [ ] S2: confirmar si "Operador" y "Supervisor" son roles distintos o el mismo con permisos.

▶️ Retomo aquí (S2.Q4):
Formular S2.Q4: "¿Existe un usuario anónimo no autenticado con acciones propias?
Mi recomendación: sí, al menos lectura pública del catálogo."
```

---

## Estados de fase (`phase`)

| Fase | Significado |
|------|-------------|
| `seleccion` | Eligiendo dominio, metodología, modo de proyecto y si `.specfounder/` se versiona (aún no empieza la entrevista). |
| `exploracion` | (Modos existente/re-spec/nuevo-con-material) `sf-map` mapea el código, o `sf-brief` organiza el material aportado → `SYSTEM-MAP.md`. |
| `vision` | (Solo proyecto nuevo, o re-spec con Visión rota) el Generador de Visión construye o valida la Visión (Sección 1). `vision_mode` registra si fue `generada` o `aportada`. |
| `entrevista` | Recorriendo las 6 secciones con grill-me (y confirmación por lotes en modo existente). |
| `cierre` | Todas las secciones completas: gate G1 (`validar_spec.py`), verificación (`sf-verify`) y revisión final del usuario, en ese orden. |
| `emitido` | El adaptador de metodología ya generó los artefactos finales y el handoff (y `sf-plan` si se pidió). Lo que se decida después y cambie el spec se corrige en su borrador y se vuelve a emitir. |

---

## Regla de oro

> **El par `session.md` + `journal.md` siempre debe poder responder, por sí solo, la pregunta: "si todo se cae ahora mismo, ¿qué pregunta exacta toca hacer al volver, y qué se decidió hasta aquí?"** Si no puede, el checkpoint está incompleto.
