---
name: sf-programa
description: Conduce proyectos grandes repartidos en módulos relacionados — lo común en PROGRAMA.md, una sesión por módulo y contratos entre ellos. Úsala con 8 o más módulos, varias ediciones o planes, varias personas, o al retomar un proyecto con PROGRAMA.md.
---

# sf-programa — Un proyecto grande, módulo a módulo

Un sistema de 12 módulos no cabe en una sesión ni en un solo SPEC. Aquí cada sesión trabaja UN solo módulo y lee de los demás solo su contrato. El script hace las cuentas: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/programa.py" <comando>`.

## Al activarte
- Hay `.specfounder/PROGRAMA.md` → `programa.py estado`. Enseña el avance en 3-5 líneas. Si hay UN solo módulo en curso, sigue con él sin preguntar; si el usuario ya nombró uno, ese (si no es el de `siguiente`, dilo en una frase y sigue); si no, pregunta cuál y recomienda el de `siguiente`. `programa.py cargar <id>` lista qué leer: ejecútalo ANTES de abrir ningún otro archivo del proyecto. Si PROGRAMA.md está a medias, retoma por `session.md`.
- No lo hay → propón el modo programa (aprobación, sola en su turno). Con el sí: `programa.py iniciar "<project_name>"` y guarda `scope: programa` (sf-checkpoint).

## A. Lo común (1-2 sesiones, una sola vez)
1. Visión, criterios de éxito y fuera de alcance (sf-vision) → PROGRAMA.md (aquí no hay SPEC.draft.md: también los supuestos van ahí).
2. Rondas sobre ediciones, planes, perfiles de usuario, políticas transversales y arquitectura común (dónde se usa, tecnologías ya decididas, servicios externos). En un SaaS para muchas empresas usa el guion de `${CLAUDE_PLUGIN_ROOT}/specfounder/domains/software-saas.md`.
3. Lista de módulos: propónla tú a partir de lo dicho, con prioridad, ediciones y dependencias, y que el usuario la corrija en un turno. Sus nombres usan los términos del glosario, nunca los de _Evitar_. Crea cada uno:
   `programa.py nuevo facturas "Facturas" --prioridad P1 --depende clientes,productos --ediciones Pro,Empresa --resumen "Emite y numera las facturas."`
   `--depende productos,existencias?`: el `?` la hace opcional, para lo que se usa solo si la edición lo incluye.
4. `programa.py validar` hasta PASS y sf-verify en modo común: contradicciones entre políticas, planes y perfiles. Las que bloquean se resuelven con el usuario en rondas de hasta 4; las advertencias, en Supuestos o en el módulo que toque.
5. Cierra lo común: guarda `phase: emitido` y una línea `CORTE · lo común, cerrado`, con Siguiente acción «elegir módulo con `programa.py estado`». Desde aquí no se vuelve a tocar salvo que cambie lo común: manda el `session.md` de cada módulo. Corte por fase.

Si ya había un SPEC.draft.md único, reparte su §3-§4 entre los módulos y lo demás en PROGRAMA.md; no vuelvas a preguntar nada.

## B. Un módulo cada vez, en las sesiones que haga falta
1. `programa.py abrir <id>` crea la sesión del módulo y lista qué leer. Lee SOLO eso.
2. Primer turno, `S1.LOTE`: lo que PROGRAMA.md y el contrato ya responden y, debajo, la primera ronda. Con el usuario, cita una política por su tema («límites del plan»), no solo por su código.
   Las T-n se heredan: anota solo excepciones. Si una excepción contradice algo común (un perfil que ya no puede hacerlo todo, otro plazo), dilo en ese mismo turno y aplica C: PROGRAMA.md nunca se queda con la versión vieja.
3. Entrevista normal sobre lo que falte, con el guion de módulo de `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/interviewer.md` y cada término al glosario (`${CLAUDE_PLUGIN_ROOT}/specfounder/agents/glossarist.md`). S5 y S6 suelen heredarse: sus lotes caben en un solo turno. Se guarda con `sesion.py guardar --modulo <id>`, y `SPEC.draft.md` va en `.specfounder/modulos/<id>/`; glosario y `adr/` son los del programa. En su SPEC, la sección 3 son las áreas del módulo, cada una con su P1/P2/P3; los `SC-n` son del módulo y los `CP-n`, del programa.
4. MODULO.md se actualiza al cerrar cada sección, no al final. Lo que el módulo necesita de otro va en `Consume`, un nombre por línea; lo que ofrece, en `Expone`; los datos que solo él modifica, en `Entidades`. Si necesita algo que nadie ofrece, apúntalo en `Consume`: `validar` lo recordará al abrir el otro.
   Un contrato solo lo leen los módulos que dependen de él: si algo obliga a otros («cada módulo borra sus datos cuando…»), es una política T-n y se añade con C. `validar` avisa cuando `Expone` nombra a quien no lo lee; resuelve ese aviso antes de cerrar.
   De otro módulo sin empezar puedes tocar solo su `depende_de`; si ya empezó, usa C.
5. Cierre, en sesión propia si ya hubo aviso de contexto o más de ~8 rondas (Siguiente acción: «cierre del módulo <id>, B.5»): `validar_spec.py .specfounder/modulos/<id>` y `programa.py validar` en PASS → sf-verify sobre el módulo, con sub-agente: los contratos ajenos los lee él, y el hilo abre solo los párrafos que señale (que cumpla cada T-n y los límites de los planes, y que PROGRAMA.md no diga lo contrario) → revisión final del usuario → `phase: emitido` → emisión (D), sin dejarla para otra sesión → guarda en la raíz (sin `--modulo`) su Siguiente acción → corte.

## C. Cambiar algo ya decidido
1. Si el usuario acaba de pedir ese cambio con sus palabras y ningún módulo empezado lo usa, aplícalo y dilo en el mismo turno; aceptar tu recomendación cuenta como pedirlo si en ella decías que cambia lo común. En los demás casos (lo deduces tú, cambia algo que él no nombró o alcanza a módulos empezados), enseña el alcance y espera su sí. Un contrato: `programa.py afecta <id>`. Algo común (plan, edición, perfil, política T-n, término, Visión): los módulos que lo usan. Con una edición nueva, decide con el usuario qué módulos la incluyen: `estado` lista los que quedan fuera; los de `ediciones: [todas]` entran solos.
2. Con el sí, corrige PROGRAMA.md o el contrato y guarda una línea CANON en el journal de la raíz (sin `--modulo`). No escribas que un módulo cerrado «no se ve afectado» sin comprobarlo: ante la duda, márcalo en el paso 3.
3. `programa.py cambio "<qué cambió>" --modulos a,b` (sin `--modulos`, todos): quedan «por revisar». Un `cambio` por cada regla tocada: el repaso solo mira lo que diga REVISAR.md. Si ningún módulo empezado lo usa, no hace falta.
4. Repaso de cada módulo marcado: lo hace un sub-agente por módulo (`general-purpose`, con la carpeta del módulo, PROGRAMA.md y REVISAR.md), que corrige lo que se deduce y devuelve en ≤ 15 líneas qué cambió y qué debe decidir el usuario. Sin sub-agentes, en la sesión de ese módulo. Con las dudas resueltas, `programa.py revisado <id>`, reemitir y anotarlo en ese módulo (`guardar --modulo <id>`, líneas `NOTA` y `EMIT`). Uno «por revisar» no se emite ni se construye.

## D. Emitir y construir
- SDD genérico: `programa.py emitir <id>` al cerrar cada módulo copia también lo común y regenera `docs/especificacion.html`. Sin sub-agente.
- Otras metodologías, lo común: un `sf-emitter` con alcance «común» antes del primer módulo, y otra vez al cerrar un módulo si cambió PROGRAMA.md, el glosario o un ADR (no en cada turno).
- Otras metodologías, los módulos: un `sf-emitter` por módulo cerrado, hasta 3 en paralelo; cada uno recibe PROGRAMA.md, el glosario y la carpeta de su módulo.
- Tareas: `TASKS.md` dentro de la carpeta del módulo. `tareas.py` y `validar_preparacion.py` aceptan esa carpeta como RUTA. Construye en el orden de olas de `estado`.
- Documentación para personas: `emitir` ya la deja al día; en otras metodologías, `sf-html` al cerrar cada módulo.

## Reglas
- Nunca abras en el hilo el SPEC ni el journal de otro módulo: si su contrato no basta, el contrato está incompleto.
- Los módulos de una misma ola pueden llevarlos personas distintas a la vez; `.specfounder/` va entonces en git y cada una toca solo su carpeta.
- Un dato, un dueño. Si dos módulos lo modifican, decide el dueño con el usuario.
