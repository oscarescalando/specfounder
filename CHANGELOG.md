# CHANGELOG

Todos los cambios notables de este proyecto se documentan aquí.
El formato se basa en [Conventional Commits](https://www.conventionalcommits.org/) y el versionado sigue [SemVer](https://semver.org/lang/es/).

<!-- NEW_RELEASES -->

## Sin publicar

Corrige lo que falló al llevar cinco entrevistas completas con un modelo real, desde la idea hasta la emisión o el plan. Lo más serio fueron dos cosas. Una sección podía darse por cerrada sin estar escrita en el borrador, y el usuario acababa aprobando un texto que después se rehacía para pasar la validación. Y un spec podía emitirse sin decir con qué se construye ni dónde guarda los datos, con todas las comprobaciones en verde. Cambian dos preguntas: al empezar se elige qué hacer con `.specfounder/` en git, y al final una sola cubre los dos bloques opcionales.

### ⚠️ Al actualizar
- **Con el instalador de Claude Code:** vuelve a ejecutarlo en tus proyectos, con `--con-barrera` si usas la barrera de commits.
- **En los demás IDE:** `python3 scripts/instalar.py <ide> <proyecto> --actualizar`. Es donde más cambia: el prompt podía leerse cortado y perder las reglas de guardado.
- **Con el plugin:** `claude plugin update specfounder@specfounder` y abre una sesión nueva.
- **El gate G1 (`validar_spec.py`) es más estricto.** No pasan un proyecto sin ningún término en el glosario, las secciones, los módulos y los flujos vacíos o con un simple «Pendiente», ni las frases de la plantilla o de un borrador a medias. Tampoco un spec de software sin arquitectura, una sección que trata de otra cosa o un «a decidir» sin recomendación. En los 24 specs reales con los que se midió no aparece ningún fallo nuevo frente a la v2.9.0.
- **El gate G7 no deja construir con algo «a decidir»** en la fase que toca. Lo que puede esperar lo dice: «a decidir en la Fase 3».
- **Las sesiones a medias siguen valiendo.** Al guardar, avisan de lo que falta por escribir en las secciones ya cerradas. Las de la v2.0 pasan solas su log a `journal.md`.

### 🚀 Funcionalidades
- **Cada sección se escribe en el borrador antes de darla por cerrada.** Si se cierra sin estar escrita, `sesion.py guardar` avisa al momento de lo que falta y dice dónde está el formato. También avisa si el glosario sigue vacío.
- **Lo que apruebas es lo que se emite.** El cierre va siempre en el mismo orden: G1, verificación y tu revisión final, que dice qué archivos apruebas. Con tu sí se emite en ese mismo turno y, en SDD genérico, `SPEC.md` y `CONTEXT.md` son copia literal de los borradores. Lo que decidas después se corrige en el borrador y se vuelve a emitir; antes se quedaba en el journal.
- **Las aprobaciones van solas y con recomendación:** qué conviene mirar antes de decir que sí. `guardar` avisa si una pregunta no la lleva.
- **El spec de software dice siempre la arquitectura:** dónde se usa, con qué se construye y dónde guarda los datos. Si no lo sabes, queda «a decidir» con la opción recomendada, no se te vuelve a preguntar hasta el plan, y el plan no empieza sin decidirlo. Lo que decidas entonces llega al spec y a las tareas.
- **Si todo es P1, te pregunta con qué lanzarías** si solo diera tiempo a la mitad. Puedes mantenerlo: es un aviso, no un fallo.
- **Git se pregunta al empezar,** si el proyecto es un repositorio: versionar `.specfounder/` (lo recomendado si hay varios autores) o ignorarla. Las guías decían cosas distintas.
- **Riesgo y observabilidad van en una sola pregunta,** antes de ofrecer el plan. Si la sesión se corta ahí, se pregunta al retomar.
- **El agente recibe qué guías tiene que abrir** al empezar la Visión, al empezar la entrevista y al retomar. Sin abrirlas se inventaba las secciones y no preguntaba por la arquitectura ni por lo que puede fallar.
- **La pregunta pendiente se guarda entera.** Si «Siguiente acción» cuenta lo que hará el agente en vez de preguntar, `guardar` lo rechaza y dice qué poner.
- **El spec y su glosario hablan igual.** G1 avisa, sin fallar, de las palabras que el propio glosario manda evitar. En _Evitar_ solo van las que alguien usó y se descartaron, no sinónimos inventados.
- **Al retomar,** si la sesión se había quedado atrás, el resumen que ves es el ya corregido.
- **`validar_spec.py` acepta la ruta de un `.md`** y `--help`.

### 🐛 Correcciones
- **En Codex, Cursor, OpenCode y Antigravity el prompt podía leerse cortado,** y el agente guardaba la sesión a mano porque no había visto cómo hacerlo. Los comandos piden ahora leerlo entero, dicen dónde acaba y con qué orden se guarda.
- **Migrar una sesión de la v2.0 no movía su log:** el journal nacía vacío y «Última decisión» salía en blanco.
- **G1 rechazaba las obras creativas** por no llevar prioridades ni flujos de usuario, y daba por no usado un término del glosario si en el spec iba en minúscula o en plural.
- **Una respuesta podía no llegar al spec sin que nada lo viera:** el verificador lo contrasta ahora también con el journal, y sus advertencias quedan anotadas con su texto.
- **En el cierre no se te vuelve a preguntar lo ya contestado:** de cada cosa que encuentra la verificación se pregunta solo la parte que falta.
- **Lo que se cambia en el cierre también se verifica:** si una respuesta tuya cambia una regla, la verificación se repite sobre ese cambio antes de pedirte la aprobación. El modelo ligero se lo saltaba; ahora `sesion.py` lo avisa al guardar.
- **Lo que dijiste al aprobar podía perderse:** `guardar` avisa si se emite sin que conste tu respuesta a la revisión final.
- **Una decisión tomada al hacer el plan no contaba:** el resumen seguía diciendo «ADRs: 0», y las guías no dejaban claro que su archivo va en `.specfounder/adr/`.
- **Lo que llega al plan «a decidir» se pregunta con una propuesta concreta:** un producto o un valor, no un requisito, y sin un ADR para lo que se cambia en unos días. Al terminar, el plan recomienda el paso siguiente.
- **`tareas.py` y el gate G7 no coincidían en `cubre S5`:** los dos aceptan ya citar entera una sección sin módulos ni flujos. Una tarea que solo cita el título de la sección 3 o la 4 no cubre nada, y se señala.
- **La idea que escribes junto a `/iniciar` se guarda desde el primer momento.** Antes se perdía si la sesión se cortaba antes de la solicitud.
- **Para quien mantiene el kit:** `validar_kit.py` comprueba que los comandos pidan leer el prompt entero y que este, pegado en `AGENTS.md`, siga cabiendo en los 32 KiB que lee Codex.

## v2.9.0 (2026-12-31)

Guardar el avance de la entrevista ya no es que el modelo escriba dos archivos a mano: es una sola orden de un script, que comprueba lo que va a guardar. En Claude Code, además, un hook avisa al agente si se le olvida. Las preguntas y las aprobaciones de la entrevista no cambian.

### ⚠️ Al actualizar
- **Con el instalador de Claude Code:** vuelve a ejecutarlo en tus proyectos, con `--con-barrera` si usas la barrera de commits. Trae el script nuevo y el aviso.
- **En los demás IDE:** `python3 scripts/instalar.py <ide> <proyecto> --actualizar`.
- **Con el plugin:** `claude plugin update specfounder@specfounder` y abre una sesión nueva.
- **Claude Code pide permiso la primera vez** que se ejecuta `sesion.py guardar`. Elige la opción de no volver a preguntar. En los proyectos por módulos lo pide una vez por módulo.
- **Las sesiones empezadas con versiones anteriores siguen valiendo.** Se guardan y se retoman sin convertirlas.

### 🚀 Funcionalidades
- **`sesion.py guardar`:** añade a `journal.md` lo que ha pasado y pone al día `session.md` con lo que toca, sin tocar lo demás. La hora, la sección en curso y las cuentas del glosario y de los ADR las pone él. Si falta la siguiente acción, si la pregunta ya está respondida o si un valor no existe, no escribe nada y dice qué corregir. Si la ronda se guarda resumida, sin sus preguntas, avisa para repetirla entera. Vale para un proyecto suelto y para cada módulo de uno grande (`--modulo`).
- **`sesion.py retomar`:** el resumen para el usuario, la pregunta pendiente tal cual y el final del journal. Si `session.md` se quedó atrás, lo marca con `⚠` para ponerlo al día antes de preguntar.
- **`sesion.py comprobar`:** `PASS` o `FAIL`, según la sesión se pueda retomar o no tal como está en disco.
- **Aviso de respuesta sin guardar (Claude Code):** si la última respuesta no ha llegado a disco, el hook de `tablero.py` se lo dice al agente antes de la siguiente pregunta o al terminar el turno. Actúa solo en la conversación que lleva la entrevista.
- **Sin Python**, o en una terminal que no admite `<<` (PowerShell), el agente hace las mismas escrituras a mano.

### 🐛 Correcciones
- **La plantilla de `session.md` llevaba una versión antigua del kit**, así que las sesiones nuevas nacían con ella. `validar_kit.py` lo comprueba ahora.
- **Al abrir un módulo** solo se contaban los términos del glosario escritos sueltos. Ahora también los que van en viñetas o en una tabla.
- **Comprobar el plugin ya no falla por haberlo usado:** si Claude Code lo lee desde este repositorio, Python deja su caché en `plugin/scripts/` y `construir_plugin.py --comprobar` la tomaba por un cambio.

## v2.8.0 (2026-12-31)

Corrige tres comprobaciones que podían dejar pasar fallos sin avisar (la lectura de tareas, el gate G7 y el clasificador de riesgo) y una que bloqueaba de más, la barrera de commits de la v2.7.1. Cada proyecto puede tener además sus propias reglas de riesgo. El flujo de entrevista no cambia.

### ⚠️ Al actualizar
- **Con el instalador de Claude Code:** vuelve a ejecutarlo en tus proyectos. Si usas la barrera de commits, hazlo con `--con-barrera`: la de la v2.7.1 bloquea líneas normales de Laravel y de Terraform.
- **En los demás IDE:** `python3 scripts/instalar.py <ide> <proyecto> --actualizar`.
- **Con el plugin:** `claude plugin update specfounder@specfounder` y abre una sesión nueva.
- **Tus reglas de riesgo ya no se pierden:** las que añadiste a `rutas-sensibles.conf` pasan a `.specfounder/rutas-sensibles.conf`, que reinstalar no toca. Las del kit que borraste vuelven; para bajar una, ponla en ese archivo con nivel `MEDIO`.
- **`tareas.py validar` y el gate G7 pueden fallar donde daban `PASS`:** si `TASKS.md` tiene tareas que no se podían leer, ahora dicen en qué línea.
- **`validar_preparacion.py --json` termina con 1 si el proyecto no está listo.** Antes terminaba siempre con 0.
- **Más cambios salen `ALTO`**, con revisión de seguridad: entre 0 y 6 archivos más de cada 100 en las doce aplicaciones públicas con las que se midió.

### 🚀 Funcionalidades
- **Reglas de riesgo de cada proyecto (`.specfounder/rutas-sensibles.conf`):** se suman a las del kit, en Claude Code, en el plugin y en los demás IDE. La que nombra lo mismo que una del kit la sustituye. Una regla mal escrita se dice con su archivo y su línea.
- **Prefijo `palabra:` en esas reglas:** casa con palabras enteras de la ruta y separa `camelCase`, así que «rol» no salta con «control».
- **CI local para quien desarrolla el kit (`.githooks/pre-push`):** antes de cada `git push`, ejecuta `validar_kit.py` sobre el último commit de cada rama o etiqueta que se sube, en una copia temporal y no en la carpeta de trabajo. Usa el `python3` del PATH y, si es otra versión, también `/usr/bin/python3`. Si algo falla o no se puede comprobar, detiene el push. Se activa una vez por clon con `git config core.hooksPath .githooks`; no se instala en los proyectos destino.

### 🐛 Correcciones
- **Tareas que se perdían (`tareas.py` y `plan.py`):** una tarea escrita con una diferencia mínima desaparecía sin aviso: de cinco se leía una y daba `PASS`. Ahora se leen las que en Markdown son lo mismo (sangrado, otra viñeta, `[X]`). Las demás, como `TG-2:` en lugar de `TG-2 ·`, se nombran con su línea, hacen fallar la validación y no cuentan como hechas en el programa ni en la documentación HTML.
- **Gate G7 (`validar_preparacion.py`):** solo miraba el borrador del spec y rechazaba todos los planes cortos. Acepta también el `SPEC.md` ya emitido y la carpeta de un plan corto, y dice qué archivo ha validado.
- **Clasificador de riesgo:** `jwt.ts`, `billing/charge.ts` o `roles.ts` se quedaban en `MEDIO`, igual que una contraseña escrita en mayúsculas (`PASSWORD = '…'`), con el nombre entre comillas (JSON, PHP) o sin comillas (YAML). Ahora suben a `ALTO`.
- **Reinstalar borraba las reglas de riesgo añadidas a mano.** Los dos instaladores las conservan.
- **Barrera de commits:** la v2.7.1 tomaba por contraseñas las reglas de validación (`'password' => 'required|string|min:8'`) y las variables de Terraform, Gradle y SQL (`password = var.clave`).

## v2.7.1 (2026-12-30)

Corrige tres protecciones que podían dar por bueno lo que no lo era: la barrera de commits, los hooks que se instalan en Claude Code y el comando con el que se verifica cada tarea. El flujo de entrevista no cambia.

### ⚠️ Al actualizar
- **Con el instalador de Claude Code:** vuelve a ejecutarlo en tu proyecto; corrige los hooks que ya tenías. Si usas la barrera de commits, hazlo con `--con-barrera`.
- **Si ya tienes `.specfounder/CAPACIDAD.md`:** vuelve a ejecutar `sf-capacidad`; ese archivo conserva el comando anterior.
- La barrera reconoce más secretos. Un valor de ejemplo pasa si lo dices en la misma línea (`# ejemplo`).

### 🐛 Correcciones
- **Barrera de commits:** un secreto entraba con `git add . && git commit`, `git commit -am` o `git -C carpeta commit`, porque solo se miraba lo que estaba preparado antes de la orden. Ahora lo revisa también un hook `pre-commit` de git, que ve lo que de verdad entra. Reconoce además claves privadas, un `.env` en la raíz y contraseñas que antes se escapaban, y señala archivo y línea sin mostrar el valor.
- **Merges locales:** la barrera los bloqueaba por el asunto que escribe git.
- **Hooks de Claude Code:** usaban rutas relativas. Con Claude en una subcarpeta, los del tablero bloqueaban tus mensajes y el de la barrera dejaba de revisar sin avisar.
- **Comando de verificación (`capacidad.py`):** en proyectos Node y PHP podía dar verde con los tests en rojo. Ahora usa el script de tests del proyecto o, si no lo hay, su herramienta de tests; sin ninguno, no propone comando. Detecta también los errores de tipos en proyectos creados con Vite, que daban siempre verde, y prueba todos los paquetes de un workspace de Rust.
- **`probar_instalacion.py`:** instala el kit en proyectos temporales y prueba allí los hooks y la barrera. `validar_kit.py` la ejecuta siempre.

## v2.7.0 (2026-12-30)

Versión con tres extensiones opcionales, que se ofrecen después de emitir el spec: matriz de riesgo, observabilidad con OpenTelemetry y diseño de la interfaz. Corrige además el clasificador de riesgo de los diffs. El flujo de entrevista no cambia.

### ⚠️ Al actualizar
- Más cambios pasan por revisión: el código que ninguna regla nombra es `MEDIO` (un `sf-evaluador-calidad`). Antes salía `SIN_RIESGO` y se saltaba la revisión.
- Reinstalar sustituye `rutas-sensibles.conf`: si lo editaste, guarda tus reglas y vuelve a añadirlas.

### 🚀 Funcionalidades
- **Guía de diseño y plantilla base de interfaz (`sf-diseno`, opcional):** crea `.specfounder/DISENO.draft.md` (principios, tokens, layouts, menús por perfil, componentes, mapa de pantallas, flujos, acceso seguro) y la plantilla base de estilos en `.specfounder/plantillas/` (`tokens.css` con el bloque `@theme` + `componentes.css`), que al aprobarse se emite a `docs/DISENO.md` junto al resto del spec. Al cerrar la emisión, el coordinator la ofrece junto a sf-plan y sf-html (solo Claude Code carga skills).
- **Layouts por tipo de uso, no un solo shell:** la guía inventaria siempre público (informativa con su menú y footer), auth (sin menú, con su flujo propio), app (menú filtrado por perfil), portal externo (B2B), exportación (PDF/Excel sin navegación, con `.no-print`/`@media print`) y admin del sistema (otra ruta, su propio login y shell, mismos tokens). Cada perfil puede tener su propio dashboard, no solo su menú.
- **Menús y navegación por perfil como estructura base:** la guía fija qué grupos y enlaces ve cada perfil en cada layout en el momento del spec — el contexto que más se pierde si se explica en plena implementación. Lo que un perfil no puede ver no se renderiza.
- **Acceso seguro en el spec de diseño:** modo de acceso (login por pasos con OTP de N dígitos, TTL, intentos y reenvío), bloqueos por fallos, vigencia de claves con política, recuperación sobre el layout auth, reconfirmación para acciones sensibles y sesiones activas. Componente `.code-input` en la plantilla base.
- **Integración con el plan:** sf-plan incluye las sub-actividades base de diseño (plantilla y layouts con sus menús) en la PRIMERA fase de TASKS.md; la configuración fina puede venir después, la base no queda para el final.
- **Cuatro modos de creación:** paso a paso por capas; copiar de un diseño existente (extracción con evidencia `archivo:línea`); partir de la plantilla base del kit; o extraer la guía de pantallas/componentes ya existentes (inventario literal de labels, columnas y clases, marcando lo inconsistente).
- **La paleta base de colores es el prerrequisito:** `sf-diseno` no diseña nada hasta que existe una paleta confirmada; si el usuario no la aporta, propone 2-3 alternativas con recomendación.
- **Plantilla base Tailwind CSS v4 que viaja con el kit:** bloque `@theme` (configuración en CSS, sin `tailwind.config`), clases de componentes en CSS plano con variables `--ds-*` (prototipo sin build y app final comparten los mismos tokens) y una guía viva `componentes.html`. Framework configurable: la guía es neutra y hay variantes para Tailwind v3, CSS plano y otros sistemas.
- **Matriz de riesgo opcional (`sf-riesgos`, `sf-analista-riesgos` y `riesgos.py`):** tras emitir el spec se pregunta si se aplica. Cubre seguridad, fallos técnicos y riesgos del proyecto, en proyectos nuevos, existentes o funcionalidades nuevas. Cada riesgo crítico o alto lleva un control comprobable que pasa a una tarea; aceptar uno sin mitigarlo exige nombre, fecha y motivo. `riesgos.py cerrar` comprueba que lo importante está probado, con comando y resultado.
- **Observabilidad opcional con OpenTelemetry (`sf-observabilidad` y `observabilidad.py`):** un contrato igual para cualquier lenguaje dice qué flujos se siguen (dinero, estados importantes, otros sistemas, segundo plano), con qué pasos y qué datos. El negocio llama solo a la API oficial; el SDK va en un único arranque, por lotes y con interruptor. Seis pruebas la dan por buena, entre ellas que apagada todo funciona igual y que el impacto no pasa del 1 % del p95. `cerrar` rechaza además el envío inmediato en el código.
- **Base común de los bloques opcionales:** la decisión queda en `session.md` (`riesgo`, `observabilidad`) y la pregunta va siempre después de emitir. Un bloque sin su guía no se ofrece.
- **Una tarea puede apuntar a un control:** `prueba: SC-1, CR-2`. `tareas.py` incluye el texto de cada id en el paquete y en el issue.
- **Gate G7:** si se decidió aplicar un bloque, exige su documento y una tarea por control. El documento debe estar completo y aprobado. Con "no", o en sesiones anteriores sin esos campos, no exige nada.

### 🐛 Correcciones
- **`clasificar_riesgo.py` ya no deja código sin revisar:** `SIN_RIESGO` queda solo para docs, tests e imágenes; acceso, permisos y pagos suben a `ALTO`.
- Las reglas de `rutas-sensibles.conf` casan en la raíz y a cualquier profundidad, sin distinguir mayúsculas. Antes `Dockerfile` o `secrets/` en la raíz y `config/.env` no coincidían.
- El clasificador cuenta también archivos borrados, renombrados y binarios y rutas con acentos, y nombra solo el archivo que contiene lo sensible.
- Prefijo `codigo:` en el conf: reglas que no miran docs, tests ni imágenes.

## v2.6.0 (2026-12-30)

Versión centrada en proyectos grandes: el trabajo se reparte por módulos y sesiones, el contexto se controla antes de que degrade los resultados y la especificación se puede enseñar en una página HTML.

### ⚠️ Al actualizar
- `sf-explore` se retira (alias de `sf-map` desde la v2.1): usa `sf-map`.
- `tareas.py validar` exige `prueba:` en cada tarea y rechaza dependencias inexistentes o en círculo.
- Si instalaste el kit dentro de un proyecto de Claude Code (sin el plugin), reinstálalo y añade el hook `PreCompact` a `settings.json`. En otros IDE, usa `instalar.py <ide> <proyecto> --actualizar`.
- Las sesiones empezadas con versiones anteriores se retoman igual.

### 🚀 Funcionalidades
- **Modo programa para proyectos grandes (`sf-programa` + `programa.py`):** lo común (ediciones, planes, perfiles, políticas `T-n`) se define una vez en `PROGRAMA.md`; cada módulo tiene su sesión, su spec y su contrato (`MODULO.md`). El script calcula estado, orden, impacto y coherencia (ciclos, contratos que no encajan, dueño único de cada dato, ediciones incompletas) y admite dependencias opcionales (`id?`), para lo que solo existe en algunas ediciones. Varias personas pueden llevar módulos distintos a la vez.
- **Contratos que obligan a quien no los lee:** `programa.py validar` avisa si el `Expone` de un módulo menciona a otros que no dependen de él. Lo que obliga a varios módulos va a una política `T-n`.
- **`programa.py emitir`:** en SDD genérico copia lo común y el módulo cerrado a `docs/spec/` y regenera la página HTML, sin sub-agente. No pisa archivos que no creó SpecFounder.
- **Repaso de módulos cerrados:** tras un cambio común lo hace un sub-agente por módulo, sin abrir sus SPEC en el hilo.
- **Guion de módulo:** preguntas para buscar huecos (valor por defecto, quién puede saltarse la regla, cómo se esquiva, cómo se deshace, lo que ya existía). `abrir` enseña lo que otros módulos ya esperan de ese y avisa si sus dependencias están sin especificar.
- **Contradicciones en lo común:** `sf-verify` gana un modo para `PROGRAMA.md` antes de abrir módulos, y una excepción que contradice lo común se avisa y se corrige allí en el momento.
- **Cambios después de cerrar:** `programa.py cambio` deja «por revisar» los módulos que ya usaban un plan, una política o un contrato modificado; no se emiten ni construyen hasta revisarlos. `estado` muestra qué módulos quedan fuera de cada edición.
- **Actualización en otros IDE:** `instalar.py <ide> <proyecto> --actualizar` sustituye el kit de una versión anterior. Antes no había forma de hacerlo sin borrarlo a mano.
- **Documentación HTML para personas (`sf-html` + `spec_html.py`):** un solo archivo con mapa de relaciones entre módulos, matriz de ediciones, glosario, decisiones y avance. 0 tokens. Usa la palabra del glosario para «edición» y enlaza cada `T-n` y `CP-n` a su texto.
- **Extensión de dominio `software-saas.md`:** guion para sistemas que usan muchas empresas: aislamiento, sitio propio al registrarse, ediciones y planes, transacciones, auditoría, observabilidad y obligaciones.
- **Plantillas** de programa, módulo, plan, tareas, ADR, issue, commit y PR. `tareas.py issue|commit|pr` las rellena; se pueden sustituir en `.specfounder/plantillas/`.
- **Tareas en paralelo sin choques:** campos opcionales `depende:` y `archivos:` en TASKS.md; `tareas.py lote` devuelve hasta 3 tareas compatibles y `sf-implementar-fase` lo usa. `tareas.py siguiente` ya incluye el fragmento del SPEC.
- **Control del contexto:** los hooks avisan al agente al 75 % del corte y piden cortar al 65 % de la ventana (máximo 150k tokens; antes, 150k fijos). Se puede cortar en cualquier ronda, el cierre de un módulo largo va en su propia sesión y, tras una compactación, el agente relee lo guardado en disco. `programa.py cargar` avisa si la carga pasa de 45 KB. `SPECFOUNDER_UMBRAL_CONTEXTO` ajusta el corte.
- **Ejemplo completo en `example/`:** Facturador, un SaaS de 24 módulos con 4 especificados: portada, paso a paso, historia de la conversación, referencia, documentación HTML y memoria de trabajo.
- **Reparto por modelo explícito (RENDIMIENTO.md §6):** script → haiku → sonnet → modelo de la sesión; `validar_kit.py` comprueba que coincide con los agentes instalados.

### ⚡ Rendimiento
- El lote de lo ya sabido y la primera ronda de cada sección van en el mismo turno: hasta un turno menos por sección.
- `coordinator.md` pasa de 21,9 KB a unos 10 KB; ocho skills reescritas ocupan cerca de la mitad. Las reglas viven en un solo sitio y cada rol se lee al llegar a su fase.
- Al retomar un módulo no se leen la sesión ni el journal de la raíz.

### 🐛 Correcciones
- El aviso de contexto alto solo se escribía en el tablero, que el agente tiene prohibido leer: nunca le llegaba.
- `tareas.py`: `siguiente TG-n` y `hecha TG-n` fallaban según el orden de los argumentos.
- Gate G7: no reconocía encabezados como `### Módulo: Gastos` frente a `S3.Módulo-Gastos`.
- Gate G1: rechazaba la Visión de una línea de la propia plantilla.
- Plugin: las skills y agentes citaban `.claude/specfounder/scripts/…`, que no existe en esa instalación; ahora usan `${CLAUDE_PLUGIN_ROOT}`. `sf-emitter` no encontraba los adaptadores de metodología.
- `session.md` guardaba la ruta absoluta del equipo en `project_root`; ahora es siempre `"."`.
- El tablero ya no crea `.specfounder/` en proyectos que no usan SpecFounder.
- El entrevistador, el README y la rúbrica de evals contradecían la regla de rondas; el flujo del coordinator tenía dos pasos 4.
- `/ayuda` en Cursor, OpenCode y Codex leía un `AYUDA.md` que no se instalaba; `/iniciar` de OpenCode apuntaba al coordinator, que tampoco se instala.
- Gate G1: un módulo P3 de un programa no podía cerrarse por no tener áreas P1.
- `marketplace.json` seguía en 2.5.0; ahora `validar_kit.py` lo vigila.

## v2.5.3 (2026-12-11)

### 🐛 Correcciones
- **Comandos `/iniciar`, `/retomar` y `/ayuda` con rutas de la instalación antigua:** apuntaban a `specfounder-v2/…` y `AYUDA.md` del proyecto, que no existen en la instalación por plugin (el contenido vive dentro del paquete). Ahora resuelven primero el paquete del plugin (`../specfounder/core/coordinator.md`, `../specfounder/domains/`, `../AYUDA.md`) y conservan el fallback a la carpeta del instalador (`specfounder-v2/…`, `AYUDA.md` del proyecto). El plugin empaqueta `AYUDA.md` (`construir_plugin.py` genera la copia; el self-test la exige).

## v2.5.2 (2026-12-11)

### 🐛 Correcciones
- **Umbral de corte por fase desacoplado del "límite del modelo":** la regla de corte (`<corte_por_fase>` en coordinator y monolito, `STATE-SCHEMA.md`, skill `sf-tablero`) ya no presenta ~150k tokens como el límite del modelo — ahora apunta al umbral de corte del entorno, que el tablero marca con ⚠. `tablero.py` lo hace configurable con `SPECFOUNDER_UMBRAL_CONTEXTO` (por defecto 150k, el de modelos de contexto 200k; súbelo en hosts de 1M).

## v2.5.1 (2026-12-09)

### 🐛 Correcciones
- **Hooks del plugin con `${CLAUDE_PLUGIN_ROOT}` entre comillas:** `claude plugin validate` reportaba 6 avisos (una ruta con espacio rompería el comando). `construir_plugin.py` genera `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tablero.py" hook`.

### 🚀 Funcionalidades
- **Marketplace local (`.claude-plugin/marketplace.json`):** el repo se registra como marketplace de Claude Code — instalación del plugin en dos comandos (`claude plugin marketplace add <repo>` + `claude plugin install specfounder@specfounder`), sin correr instalador.
- **Plugin probado de punta a punta:** instalación real verificada — `claude plugin validate` sin errores; inventario carga 26 skills / 10 agentes / 6 hooks con costo always-on ~2,155 tokens; en un proyecto de prueba los hooks del plugin alimentaron `.specfounder/TABLERO.md` y la skill se invocó con namespace `specfounder:iniciar`.

## v2.5.0 (2026-12-09)

### 🚀 Funcionalidades
- **SurfaceSpec fail-closed (`superficies.py` + `integrations/SUPERFICIES.md`):** una sola tabla declara qué soporta cada IDE (sub-agentes, skills, comandos, hooks, regla siempre-on, presupuesto). Lo no declarado NO existe: el instalador no lo asume aunque el host "quizá" lo tenga. La tabla del doc está generada entre marcadores y `validar_kit.py` vigila su drift.
- **Instalador genérico (`instalar.py`):** `python3 scripts/instalar.py opencode|codex|cursor|antigravity <proyecto>`. Lleva a cada host solo lo que declara: kit mínimo (monolith + persistence) y gates python3 SIEMPRE; comandos y regla según superficie. Modo **puntero** por defecto — la regla del host (~0,4 KB) ordena LEER el monolito: ~0 tokens siempre-on; `--siempre` lo incrusta y avisa si rebasa el presupuesto del host. Idempotente, respeta contenido preexistente de AGENTS.md/.mdc, y `--comprobar` hace drift check del monolito vendido y de la regla.
- **Distribución como plugin de Claude Code (`construir_plugin.py` → `plugin/`):** comandos, 10 agentes con su frontmatter, 22 skills, hooks del tablero y gates — todo generado desde las fuentes canónicas. `plugin/` es un artefacto generado como EMPEZAR-AQUI o REFERENCIA: `validar_kit.py` lo vigila con `--comprobar`.
- **Inventario de capacidad (`capacidad.py` + skill `sf-capacidad`):** detecta git, runners de test, typecheck, lint y CI por sus manifiestos — sin ejecutar nada — y fija el comando de verificación único que consumen `sf-implementar`/`sf-implementar-fase`/`sf-revisar` (`.specfounder/CAPACIDAD.md`). Sin capacidad declarada, sf-implementar no delega: se pacta el modo de verificación contigo.

### 🐛 Correcciones
- **Enlaces de skills rotos en destino (latente):** los `../persistence/…` de las SKILL.md funcionaban en el repo pero quedaban apuntando a nada en `.claude/skills/` instaladas. Ahora el instalador y el plugin los reapuntan a la copia del kit (`../../specfounder/…`), con regla nueva en `validar_kit.py` que exige que todo `../` salga hacia una skill hermana o una pieza declarada del kit.

### ⚡ Rendimiento
- Presupuestos físicos por host en la tabla de superficies: claude-code 9,5 KB (lo vigila `validar_kit.py`); los hosts sin skills arrancan en ~0 tokens siempre-on (modo puntero), y si se elige `--siempre` se avisa al rebasar 4 KB.
- `validar_kit.py` pasa a **197 comprobaciones**: superficies↔comandos↔HERRAMIENTAS consistentes, tabla de SUPERFICIES.md al día, plugin/ al día, enlaces de skills reapuntables, self-tests de los 7 scripts nuevos.

## v2.4.0 (2026-12-09)

### 🚀 Funcionalidades
- **Ciclo completo post-handoff:** 7 skills nuevas para el proyecto destino — `sf-implementar` / `sf-implementar-fase` (ejecución de TASKS.md tarea a tarea o por fases en lote, con delegación al sub-agente `sf-implementador`), `sf-plan-corto` (carril corto: plan de 1-3 fases sin spec completo para cambios chicos), `sf-revisar` (revisión por capas según el riesgo real del diff), `sf-documentar` (parches mínimos de docs por fase/release), `sf-retro` (3 preguntas → regla o re-spec) y `sf-crear-regla` (destila la convención aprendida e instálala en CLAUDE.md/AGENTS.md/.cursorrules — mismo texto en todos los IDEs).
- **6 sub-agentes del ciclo destino:** `sf-implementador` (sonnet, 45T), `sf-evaluador-calidad` (inherit, 30T), `sf-revisor-seguridad` (inherit, 30T), `sf-refutador` (sonnet, 20T — máximo 3 ataques desarrollados), `sf-depurador` (sonnet, 40T, **sin Write/Edit**: diagnostica, el fix lo aplica otro) y `sf-documentador` (haiku, 25T). Todos con `maxTurns` acotado (RENDIMIENTO §8) y salida estructurada.
- **Gate G7 (`validar_preparacion.py`, 0 tokens):** ¿el proyecto está listo para implementar? Encadena G1 + forma del TASKS.md + trazabilidad completa: cada `cubre S<n>.X` existe en esa sección del SPEC y cada `prueba: SC-n` corresponde a un criterio real. `sf-implementar` no implementa sobre una traza rota.
- **Cola de tareas (`tareas.py`, 0 tokens):** `lista/siguiente TG-n/hecha TG-n/validar` sobre el formato literal de TASKS.md que `sf-plan` define; `siguiente` arma el paquete de trabajo (fase + tarea + cubre + prueba).
- **Carril corto (`plan.py`, 0 tokens):** `validar/siguiente/estado` sobre `docs/planes/<slug>/plan.md` — fases como cortes verticales demostrables, no capas.
- **Revisión por riesgo (`clasificar_riesgo.py` + `rutas-sensibles.conf`, 0 tokens):** clasifica un diff en SIN_RIESGO (docs/tests) / MEDIO (diff grande o ruta de riesgo) / ALTO (ruta o contenido sensible). Solo ALTO paga `sf-revisor-seguridad` y `sf-refutador`; el conf neutro es editable por proyecto.

### ⚡ Rendimiento
- El hilo principal del destino nunca implementa ni lee el código base entero: arma paquetes acotados y delega; la revisión con sub-agentes solo se dispara cuando el clasificador la pide.
- `validar_kit.py` pasa a 162 comprobaciones: valida los 10 `emit_agent` del instalador (modelo/tools/maxTurns), exige que `sf-depurador` no lleve Write/Edit y cuenta el presupuesto always-on sobre todos los agentes (6,9/9,5 KB).
- El instalador copia los 4 scripts nuevos + `rutas-sensibles.conf` al destino (`.claude/specfounder/scripts/`).

## v2.3.0 (2026-12-09)

### 🚀 Funcionalidades
- **Entrevista por rondas:** una ronda = hasta 4 preguntas de descubrimiento ya respondibles, cada una con "Mi recomendación:"; la que dependa de otra espera a la ronda siguiente. Las **aprobaciones van SIEMPRE solas** en su turno (gates, lotes `S{n}.LOTE`, validación de Visión). Checkpoint por ronda, no por pregunta. Reduce los turnos de entrevista 3-4× sin agrupar descubrimiento dependiente.
- **Corte por fase:** al cerrar cada fase (seleccion · exploracion · vision · entrevista · cierre · emitido) la sesión se cierra de verdad con la "Siguiente acción" exacta en `session.md`; nunca se continúa con contexto saturado (~150k). Protocolo en STATE-SCHEMA + prefijo `CORTE` en el journal.
- **Intake registrado (`sf-solicitud`):** el pedido original del usuario queda intocable, se normaliza a prompt SDD con registro de ajustes y se aprueba (gate solitaria) antes de Visión/mapeo; todo alcance propuesto por el agente sin pedido explícito se marca `[inferido]`. Nuevos `solicitudes/` en `.specfounder/` + plantilla `solicitud.template.md` + prefijo `SOL`.
- **Gate G1 como script (`validar_spec.py`, 0 tokens):** forma y completitud del spec de forma binaria — placeholders, cabos sueltos, 6 secciones numeradas (funciona con los perfiles de dominio que renombran etiquetas), Visión ≤ 2 párrafos, ≥ 2 SC, fuera de alcance, ≥ 1 módulo P1, error path por flujo, topes de tamaño, términos huérfanos del glosario. `sf-validate` lo corre como Nivel 0; el checklist en prosa deja de estar copiado.
- **Tablero vivo (`tablero.py` + hooks + `sf-tablero` + sub-agente `sf-cronista`):** plan, trabajo delegado con su costo, consultas y contexto del último turno visibles en `.specfounder/TABLERO.md` sin gastar un token del hilo. El cronista (haiku, `maxTurns: 6`) redacta el resumen para quien vuelve tras una pausa.
- **Doble barrera de commits opcional (`--con-barrera`):** hook `commit-msg` (Conventional Commits + sin atribución de IA) + hook `PreToolUse` que escanea el diff staged por secretos (claves privadas, AKIA, tokens, JWT, `.env`). El instalador la deja en verde y documenta la política en el CLAUDE.md del destino.

### ⚡ Rendimiento
- El instalador copia los gates deterministas al destino (`.claude/specfounder/scripts/`) con `--self-test` verificable.

### 📝 Documentación
- STATE-SCHEMA: ids de ronda `S{n}.R{m}`, protocolo de corte por fase, directorio `solicitudes/`.
- `RENDIMIENTO.md` §3 reescrito (lotes + rondas + corte por fase) y reglas inviolables actualizadas en README.

### ⚠️ Cambios de política (adoptados explícitamente)
- **Rondas de entrevista** sustituyen a "una pregunta de descubrimiento por turno" (medición del derivado: 7 aprobados en 8 minutos y contenido real en volcados libres, vs 3-4× menos turnos con rondas).
- **Commits sin atribución de IA** en proyectos destino con `--con-barrera` (política del proyecto destino; este repo conserva su convención).

## v2.2.0 (2026-12-09)

### 🚀 Funcionalidades
- **`validar_kit.py` — el kit se valida solo:** 99 comprobaciones deterministas (versión única en README/CHANGELOG/RELEASE-NOTES/coordinator, skills con `name` = carpeta y descripción-trigger ≤ 300, enlaces y `references/` sin huérfanas, sub-agentes con `model`/`tools`/`maxTurns` en el instalador, paridad coordinator↔monolito, EMPEZAR-AQUI al día, topes de tamaño). Su primera pasada real corrigió 3 descripciones que se pasaban del tope.
- **Presupuesto de contexto siempre-verificado:** lo que se carga en todo turno (descripciones de skills + agentes) queda acotado a 9,5 KB y el validador lo reporta (hoy: 3,5 KB).
- **Catálogo autogenerado (`generar_referencia.py` + `specfounder-v2/REFERENCIA.md`):** skills, agentes, comandos, dominios, metodologías y scripts desde el propio kit, con `--comprobar` para CI. Fin del drift documental.
- **Medición de tokens reales (`medir_sesiones.py`):** costo por sesión, sub-agente y fase desde las transcripciones locales de Claude Code, para decidir cada optimización con datos y no con impresiones.
- **`maxTurns` por sub-agente** (explorador 40 · verificador 40 · emisor 50) en el instalador: acota el coste cuadrático de los turnos; ante el tope, el informe parcial con su cobertura declarada sustituye al agente gigante.
- **Delegación acotada en el coordinator:** un sub-agente = UNA tarea acotada ("entrada grande, respuesta pequeña"); ante informe incompleto se relanza con un encargo más estrecho, nunca con el mismo gigante.
- **Verificador con conteo primero** (`N refutados · M indecidibles · K verificados · J no verificados`; lo no comprobado nunca sale como verificado) y **emisor por prioridad** (módulos P1 primero, pendiente declarado).

### ⚡ Rendimiento
- **Jerarquía de coste del conocimiento** (`RENDIMIENTO.md` §8): script (0 tokens) → skill (bajo demanda) → sub-agente (entrada grande/respuesta pequeña) → always-on (último recurso), con la regla dura "si añades always-on, recorta otra cosa".
- **Anatomía de skill** (`skills/ANATOMIA.md`): descripción = trigger, convenciones en `references/`, lo determinista en `scripts/`, objetivo ≤ 80 líneas (tope duro 120). La aplica `validar_kit.py`.

### 📝 Documentación
- `CLAUDE.md` con el paso catálogo + validación antes de cerrar cambios; README con los nuevos scripts y `REFERENCIA.md`.

## v2.1.0 (2026-07-09)

### 🚀 Funcionalidades
- **Mapeo agéntico de sistemas existentes (`sf-map`):** inventario determinista + exploradores en paralelo por dimensión → `SYSTEM-MAP.md` con evidencia (`archivo:línea`), términos candidatos, decisiones detectadas y cobertura declarada.
- **Verificación adversarial (`sf-verify`):** sub-agente `verifier` que intenta refutar las inferencias del mapa y hace la pasada anti-contradicciones del spec antes de emitir.
- **Confirmación por lotes (`S{n}.LOTE`):** en brownfield, cada sección arranca confirmando en un turno lo que el material ya responde; el grill-me queda solo para lo ausente (~40 → ~12-15 turnos).
- **Nuevas skills:** `sf-validate` (checklist del spec + validación del formato destino, incl. `openspec validate --strict`), `sf-plan` (puente spec → plan/tareas por metodología) y `sf-drift` (re-spec dirigido por `git diff` desde la última emisión).
- **Entrevista ampliada:** criterios de éxito medibles (S1.Q4), fuera de alcance explícito (S1.Q5), prioridades P1/P2/P3 por módulo (S3.Q5) y captura de supuestos.
- **Modo `nuevo-con-material` + skill `sf-brief`:** para proyectos nuevos donde el usuario ya tiene material escrito (p. ej. un microservicio con sus APIs documentadas: URLs, estructuras, flujos, lógica). El material se normaliza en `SYSTEM-MAP.md` (evidencia = fuente del material), la Visión se deriva y valida en un turno (`vision_mode: derivada`), y la entrevista corre por lotes cubriendo solo lo ausente. Incluye la **extensión del perfil software para servicios que consumen APIs** (contrato expuesto, resiliencia por dependencia, inventario de APIs, secretos/observabilidad/SLA) y la tabla "APIs consumidas" en la plantilla del SPEC.
- **Instalador para Claude Code:** `scripts/install-claude-code.sh` deja comandos, sub-agentes batch, skills y material de referencia listos en un paso.

### ⚡ Rendimiento
- **Arquitectura invertida:** lo interactivo (entrevista, visión, glosario, ADR) lo conduce el hilo principal con "sombreros"; los sub-agentes (`sf-explorer`/`sf-verifier`/`sf-emitter`) hacen solo trabajo batch en contexto aislado — el código crudo ya no entra al hilo de la entrevista.
- **Checkpoint estructuralmente barato:** `journal.md` solo-append (histórico completo, nunca se condensa) + `session.md` cursor mínimo que se reescribe entero + `SPEC.draft.md` consolidado por sección.
- **Carga perezosa implementada:** solo el perfil de dominio activo al inicio; el adaptador de metodología recién en la emisión.
- `RENDIMIENTO.md` reescrito con la jerarquía real de ahorro y el tiering de modelos honesto (aplica a sub-agentes, no a skills).

### 🛠 Correcciones
- Comandos de Claude Code/OpenCode: el frontmatter ahora es lo primero del archivo (antes un comentario HTML lo invalidaba).
- `methodology` siempre presente en `session.md` (`creative-bible` en dominios creativos).
- Versionar `.specfounder/` en git pasa de default implícito a decisión explícita del usuario.
- `EMPEZAR-AQUI.md` se regenera desde el monolito canónico con `scripts/build-empezar-aqui.sh` (fin del drift entre copias).

### 📝 Documentación
- Adaptadores actualizados a los formatos vigentes: OpenSpec (workflow `/opsx`, `### Requirement:`/`#### Scenario:` con SHALL, deltas, `openspec validate`) y GitHub Spec-Kit (plantilla oficial: User Stories P1-P3 con Independent Test, Given/When/Then, `FR-NNN`, Key Entities desde el glosario, `SC-NNN`, un spec por módulo P1, comandos `/speckit.*`).
- `CLAUDE.md` versionado como guía del repo; README con la arquitectura real; `evals/` con escenarios dorados para evaluar cambios al sistema.

## v2.0.0 (2026-06-15)

### 🚀 Funcionalidades
- SpecFounder v2: sistema multi-agente, multi-dominio, multi-metodología y multi-herramienta, con memoria persistente (`.specfounder/`).
- Generador de Visión (construir o aportar), con normativa inviolable de Visión ≤ 2 párrafos.
- Comandos de arranque `/iniciar`, `/retomar` y `/ayuda` (cargadores por herramienta).
- Dominios de código y creativos (novela, serie de imágenes, guion de video, custom) sobre una espina universal de 6 secciones.

### ⚡ Rendimiento
- Estrategia de eficiencia de tokens (`specfounder-v2/RENDIMIENTO.md`): modelo por rol (Opus/Sonnet/Haiku) y checkpoint incremental con `session.md` magro.

### 📝 Documentación
- README, AYUDA.md, guías de integración por herramienta, esquema de estado y licencia MIT.
