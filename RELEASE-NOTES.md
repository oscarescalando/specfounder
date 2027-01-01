# Notas de versión — v2.9.0 (2026-12-31)

## 📢 Novedades
- **Guardar la entrevista es una sola orden:** tras cada respuesta, un script anota lo que has decidido y la siguiente pregunta tal cual. Si falta algo o no cuadra, no escribe nada y le dice al agente qué corregir.
- **Aviso si falta guardar (Claude Code):** si tu última respuesta no ha llegado a disco, el agente lo sabe antes de la siguiente pregunta o al terminar el turno.
- **Retomar avisa si la sesión se quedó atrás:** `/retomar` muestra el resumen y la pregunta pendiente. Si falta algo por poner al día, lo marca con `⚠` para no volver a preguntártelo.

## 🐛 Correcciones
- **Las sesiones nuevas llevan el número de versión correcto del kit.** Antes nacían con uno antiguo.
- **Al abrir un módulo se cuentan todos los términos del glosario**, también los que están en viñetas o en una tabla.

## ⚠️ Cambios a tener en cuenta
- Claude Code te pedirá permiso la primera vez que guarde. Elige la opción de no volver a preguntar.
- El aviso solo existe en Claude Code. En los demás IDE el agente usa el mismo script, pero nada le avisa si se olvida.
- Las sesiones que ya tenías siguen valiendo, sin convertir nada.

## 🆙 Cómo actualizar
- **Plugin:** `claude plugin update specfounder@specfounder` y abre una sesión nueva.
- **Instalador de Claude Code:** vuelve a ejecutar `./scripts/install-claude-code.sh <proyecto>`, con `--con-barrera` si usas la barrera.
- **Los demás IDE:** `python3 scripts/instalar.py <ide> <proyecto> --actualizar`.
- Detalle en [CHANGELOG.md](CHANGELOG.md).

## v2.8.0 (2026-12-31)

## 📢 Novedades
- **Reglas de riesgo de cada proyecto:** decide qué archivos del tuyo son delicados en `.specfounder/rutas-sensibles.conf`. Se suman a las del kit en cualquier IDE, y reinstalar ya no las borra.

## 🐛 Correcciones
- **Ninguna tarea se pierde en silencio:** si `TASKS.md` tiene una tarea que no se puede leer, la validación falla y dice en qué línea está.
- **El gate G7 acierta en los dos sentidos:** acepta los planes cortos y el `SPEC.md` ya emitido, y con `--json` también falla si el proyecto no está listo.
- **Más código delicado pasa por la revisión de seguridad:** archivos como `jwt.ts`, `billing/charge.ts` o `roles.ts`, y más formas de dejar una contraseña escrita en el código.
- **La barrera de commits ya no bloquea líneas normales** de Laravel, Terraform, Gradle o SQL, como hacía la de la v2.7.1.

## ⚠️ Cambios a tener en cuenta
- Más cambios salen `ALTO` y pasan por la revisión de seguridad, que gasta algo más de tokens. Si una regla no encaja en tu proyecto, bájala en `.specfounder/rutas-sensibles.conf`.
- Un `TASKS.md` que daba `PASS` puede fallar: tenía tareas que antes se perdían.
- Si usas `validar_preparacion.py --json` en un script, ahora termina con 1 cuando el proyecto no está listo.

## 🆙 Cómo actualizar
- **Plugin:** `claude plugin update specfounder@specfounder` y abre una sesión nueva.
- **Instalador de Claude Code:** vuelve a ejecutar `./scripts/install-claude-code.sh <proyecto>`, con `--con-barrera` si usas la barrera.
- **Los demás IDE:** `python3 scripts/instalar.py <ide> <proyecto> --actualizar`.
- Detalle en [CHANGELOG.md](CHANGELOG.md).

## v2.7.1 (2026-12-30)

## 🐛 Correcciones
- **La barrera de commits frena los secretos se haga como se haga el commit:** antes, algunas formas habituales se la saltaban. Ahora la aplica también git, sea quien sea quien haga el commit.
- **Los hooks funcionan desde cualquier carpeta:** si Claude trabajaba en una subcarpeta, tus mensajes podían quedar bloqueados.
- **La verificación de cada tarea ya no da verde con los tests en rojo** en proyectos Node y PHP.

## ⚠️ Cambios a tener en cuenta
- Si usas el instalador de Claude Code, vuelve a ejecutarlo en tu proyecto; con `--con-barrera` si usas la barrera.
- En cada clon nuevo, activa la barrera con `git config core.hooksPath .githooks`.
- Si ya tenías `.specfounder/CAPACIDAD.md`, vuelve a ejecutar `sf-capacidad`: ese archivo conserva el comando anterior.

## v2.7.0 (2026-12-30)

## 📢 Novedades
- **Matriz de riesgo (`sf-riesgos`, opcional):** al terminar la definición, califica los riesgos de seguridad, técnicos y del proyecto, y convierte los controles en tareas con su prueba. Tú decides qué se acepta sin mitigar.
- **Observabilidad (`sf-observabilidad`, opcional):** poder seguir paso a paso lo importante, como un pago o una venta, con el estándar OpenTelemetry, en cualquier lenguaje, con un límite de impacto y un interruptor para apagarla.
- **Spec de diseño de la interfaz (`sf-diseno`, opcional):** guía de diseño (tokens, layouts, menús por perfil, componentes, mapa de pantallas, flujos, acceso seguro) más la plantilla base de estilos del proyecto en `.specfounder/plantillas/`. Al aprobarse, se emite a `docs/DISENO.md` junto al resto del spec.
- **Layouts por tipo de uso:** público, auth (sin menú), app con menú por perfil, portal externo, exportación a PDF/Excel sin navegación y admin del sistema con su propia ruta — todos con los mismos tokens. Cada perfil puede tener su dashboard propio.
- **Menús por perfil decididos en el spec**, no en plena implementación: qué ve cada perfil en cada layout es contexto que se pierde si se explica después.
- **Acceso seguro desde el diseño:** login por pasos con OTP, vigencia de claves, bloqueos, recuperación y sesiones activas, con el componente de código en la plantilla.
- **En el plan desde el principio:** las tareas de plantilla y layouts entran en la primera fase de implementación.
- **Cuatro modos de crearla:** paso a paso, copiar de un diseño existente, partir de la plantilla base del kit o extraer de pantallas ya existentes. En todos, primero se confirma una paleta base de colores: nada se diseña sin ella.
- **Plantilla base Tailwind CSS v4:** tokens en un bloque `@theme` y componentes en CSS plano — el prototipo sin build y la app final comparten los mismos tokens. La guía de diseño es neutra al framework; Tailwind es el default, no una obligación.
- **Se ofrece al cerrar la emisión**, junto a sf-plan y sf-html, solo si el proyecto tiene UI.

## ⚠️ Cambios a tener en cuenta
- Más cambios pasan por revisión: el código que ninguna regla nombra es ahora `MEDIO`; antes se saltaba la revisión. Gasta algo más de tokens.
- Reinstalar sustituye `rutas-sensibles.conf`: si lo editaste, guarda tus reglas antes.
- Las sesiones anteriores se retoman igual; los bloques opcionales no exigen nada si no los aplicas.

## v2.6.0 (2026-12-30)

## 📢 Novedades
- **Proyectos grandes por módulos:** define lo común una vez y trabaja cada módulo en su propia sesión, sin arrastrar los demás.
- **Tu spec en HTML:** un archivo para enseñar a cualquier persona, con el mapa de relaciones entre módulos.
- **Guion para SaaS** que usan muchas empresas: sitio propio, planes, ediciones, transacciones, auditoría y observabilidad.
- **Plantillas** para spec, tareas, issues, commits y PR, personalizables por proyecto.
- **Control del contexto:** el agente avisa y corta la sesión antes de que el contexto alto empeore los resultados; retomas en el punto exacto con `/retomar`.
- **Ejemplo completo** en [`example/`](example/README.md): un SaaS de facturación con su documentación y la historia de cómo se creó.
- **Menos contexto por sesión** y un reparto claro: los scripts calculan, los modelos económicos transcriben y ejecutan, el más fuerte decide.

## ⚠️ Cambios a tener en cuenta
- `sf-explore` desaparece: usa `sf-map`.
- `tareas.py validar` exige ahora `prueba:` en cada tarea, como ya hacía el gate G7, y rechaza dependencias inexistentes o en círculo.
- Si instalaste el kit dentro de un proyecto de Claude Code (sin el plugin), reinstálalo y añade el hook `PreCompact` a `settings.json`; sin él no hay aviso al compactar.
- Las sesiones empezadas con versiones anteriores se retoman igual; `scope` se considera `proyecto` si falta.

## 🆙 Cómo actualizar
- **Plugin:** `claude plugin update specfounder@specfounder` y reinicia la sesión.
- **Instalador:** vuelve a ejecutar `./scripts/install-claude-code.sh <proyecto>`; no toca `.specfounder/`.
- Detalle en [CHANGELOG.md](CHANGELOG.md).

## 👥 Contribuidores
- Ing. Oscar Lobo
