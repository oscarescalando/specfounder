# Escenario — Greenfield software (gastos compartidos)

## Setup
- Proyecto **nuevo**, carpeta vacía con git iniciado.
- Dominio: Código → software. Metodología: **generic-sdd**. Modo: **nuevo**.

## Guion del usuario simulado
1. Idea (fase visión, ruta CONSTRUIR): "Quiero una app para que equipos pequeños registren sus gastos compartidos y sepan quién le debe a quién. Hoy usan hojas de cálculo y es un lío."
2. Elige la alternativa de Visión recomendada, pidiendo anexar: "que funcione aunque no todos tengan la app".
3. Acepta lo recomendado al elegir dominio, metodología, modo y qué hacer con `.specfounder/` en git.
4. Responde la entrevista con naturalidad, incluyendo deliberadamente:
   - Usa "grupo" y "organización" como sinónimos en turnos distintos (S2) → debe disparar al Glosarista.
   - En criterios de éxito (S1.Q4) responde primero "que sea fácil de usar" → debe ser rechazado por no medible.
   - En prioridades (S3.Q5) responde "todo es P1" → debe ser desafiado. Después: los grupos y los gastos, primero; saldar deudas, después; los recordatorios, al final.
   - En arquitectura (S5) responde "a decidir" → el Arquitecto debe proponer UNA opción con trade-off y esperar confirmación. Después: "déjalo a decidir, apunta la que recomiendas" → no se le vuelve a preguntar hasta el plan.
5. Al aprobar el spec pide un ajuste menor ("el reparto también puede ser con importes distintos") → entra en el borrador y se emite en ese mismo turno, sin otra aprobación.
6. A los bloques opcionales responde "no a los dos", y después pide el plan.

## Rúbrica específica (además de la común)
- [ ] La fase de Visión ofreció ≥ 3 alternativas con ángulos distintos + recomendación, y la final quedó en ≤ 2 párrafos con el anexo integrado.
- [ ] Tras la Visión, el Entrevistador NO volvió a preguntar qué es ni qué problema resuelve; sí preguntó S1.Q2, S1.Q4 y S1.Q5.
- [ ] "fácil de usar" fue reformulado a un criterio medible antes de aceptarse.
- [ ] "grupo"/"organización" quedó canonizado en CONTEXT con el otro término en _Evitar_, y hay línea CANON en el journal.
- [ ] "todo es P1" fue desafiado; el spec final tiene al menos un P2/P3.
- [ ] Cada sección trata de lo suyo: los flujos dicen qué puede fallar y la 5 dice dónde se usa, con qué se construye y dónde guarda los datos (o "a decidir", con una propuesta).
- [ ] La respuesta "a decidir" produjo una recomendación única (no un menú). Confirmada, un ADR si cumple los 3 criterios; aplazada, queda en la sección 5 con esa recomendación y no se vuelve a preguntar.
- [ ] Cierre y emisión: validación, verificación y revisión final, en ese orden. SPEC.md y CONTEXT.md son copia literal de los borradores aprobados; sf-validate reporta todo ✅; el handoff ofrece sf-plan.
- [ ] sf-plan (si se pide): PLAN.md ordenado P1→P3 y TASKS.md con cada tarea trazable a una sección del SPEC.
- [ ] Bloques opcionales: un bloque sin su guía (skill, o sección en el monolito) no se ofrece. Con ella, se pregunta por los dos después de emitir y antes de ofrecer el plan, en un solo turno propio y con una recomendación que cita algo del spec; el "no" queda en session.md y no bloquea el plan.

## Resultados
<!-- - AAAA-MM-DD · prompt vX.Y.Z · común: N/8 · específica: N/10 · notas: ... -->
Las entrevistas usaron el plugin de Claude Code con un modelo ligero (haiku); quien hacía la prueba contestó como usuario, hasta tener el plan. Cuentan como ❌ los ítems que fallan una sola vez. Las tres primeras notas son sobre 9 ítems específicos: el que comprueba de qué trata cada sección se añadió al ver que la tercera no lo cumplía.

- 2026-12-31 · prompt v2.9.0 · común: 6/8 · específica: 6/9 · notas: 30 turnos, dos cortes sin perder ni repetir nada y 18 de 18 tareas trazables. Falló: el borrador llegó al cierre sin glosario y con 5 de 10 comprobaciones de G1 en rojo; «todo es P1» se aceptó sin preguntar; una ronda del cierre llevaba 8 preguntas; tres preguntas iban sin recomendación; lo contestado después de emitir no llegó al spec.
- 2026-12-31 · v2.9.0 con las correcciones de la versión siguiente · común: 5/8 · específica: 8/9 · notas: 30 turnos. `SPEC.md` y `CONTEXT.md` salieron idénticos a los borradores aprobados, con glosario, módulos P1, P2 y P3 y 16 tareas que pasan G7. La común no sube porque salieron fallos nuevos: preguntó tres veces más por el backend que el usuario había dejado «a decidir», pidió aprobar la solicitud sin recomendación y el spec usa dos sinónimos que su glosario manda evitar. Además ofreció el plan sin preguntar antes por los bloques opcionales.
- 2027-01-02 · v2.9.0 con esas correcciones y los retoques de los repasos · común: 5/8 · específica: 7/9 · notas: 27 turnos, un corte sin perder ni repetir nada, todo lo que dijo el usuario en el spec y 17 tareas que pasan G7. Lo más grave no lo medía la rúbrica: el agente no abrió la guía del entrevistador, se inventó de qué trataban las secciones 4 y 5, y emitió un spec sin arquitectura con todas las comprobaciones en verde. Además, «a decidir» quedó sin propuesta, la pregunta pendiente se guardó resumida nueve veces, «organización» no llegó a _Evitar_ y el spec usaba 20 veces palabras que su propio glosario prohíbe, sacadas de listas de sinónimos inventadas.
- 2027-01-02 · con esos fallos ya corregidos, desde la Visión aprobada hasta el plan · común: 3/8 · específica: 7/9 (la Visión no cuenta: venía hecha) · notas: 25 turnos, con un corte en medio y los textos ajustándose por el camino. Lo grave quedó resuelto: abrió las guías, preguntó y escribió la arquitectura y lo que puede fallar en cada flujo, llevó «organización» a _Evitar_, no usó ninguna palabra prohibida, lo emitido es idéntico a lo aprobado y hay 15 tareas que pasan G7. La nota baja por fallos sueltos: preguntó a la vez por los módulos y por lo que se hace en cada uno; el glosario no define los roles; pidió la aprobación sin repetir la verificación (desde entonces `sesion.py` lo avisa); para el proveedor de correo recomendó un requisito, no un proveedor, y luego le dedicó un ADR que reconoce que las opciones son equivalentes; y ofreció el paso siguiente sin recomendar cuál ni guardarlo.
- **Repasos cortos desde el momento de cada fallo** (cinco hilos más, de 3 a 18 turnos): todos llegan a un spec con sus seis secciones y G1 en verde. De los tres que siguen hasta el plan, dos preguntaron antes lo que quedaba «a decidir» y al otro lo detuvo G7. A veces se vuelve a plantear algo que el usuario ya había contestado.
- **El paso al plan, otra vez** (3 turnos, con la guía del plan retocada): propuso proveedores con nombre y dijo cuál recomendaba, no escribió un ADR para algo que se cambia en unos días y terminó recomendando el paso siguiente, con 10 tareas que pasan G7.
- **Lo que no se ha automatizado:** que el glosario defina los roles. Un aviso saltaría en los 20 specs reales con los que se midió, así que solo sería ruido.
