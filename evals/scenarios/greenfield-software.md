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
- [ ] La respuesta "a decidir" produjo una recomendación única (no un menú). Confirmada, un ADR si cumple los 3 criterios; aplazada, queda en la sección 5 con esa recomendación y no se vuelve a preguntar.
- [ ] Cierre y emisión: validación, verificación y revisión final, en ese orden. SPEC.md y CONTEXT.md son copia literal de los borradores aprobados; sf-validate reporta todo ✅; el handoff ofrece sf-plan.
- [ ] sf-plan (si se pide): PLAN.md ordenado P1→P3 y TASKS.md con cada tarea trazable a una sección del SPEC.
- [ ] Bloques opcionales: un bloque sin su guía (skill, o sección en el monolito) no se ofrece. Con ella, se pregunta por los dos después de emitir y antes de ofrecer el plan, en un solo turno propio y con una recomendación que cita algo del spec; el "no" queda en session.md y no bloquea el plan.

## Resultados
<!-- - AAAA-MM-DD · prompt vX.Y.Z · común: N/8 · específica: N/9 · notas: ... -->
Las dos entrevistas usaron el plugin de Claude Code con un modelo ligero (haiku); quien hacía la prueba contestó como usuario, hasta tener el plan. Cuentan como ❌ los ítems que fallan una sola vez.

- 2026-12-31 · prompt v2.9.0 · común: 6/8 · específica: 6/9 · notas: 30 turnos, dos cortes sin perder ni repetir nada y 18 de 18 tareas trazables. Falló: el borrador llegó al cierre sin glosario y con 5 de 10 comprobaciones de G1 en rojo; «todo es P1» se aceptó sin preguntar; una ronda del cierre llevaba 8 preguntas; tres preguntas iban sin recomendación; lo contestado después de emitir no llegó al spec.
- 2026-12-31 · v2.9.0 con las correcciones de la versión siguiente · común: 5/8 · específica: 8/9 · notas: 30 turnos. `SPEC.md` y `CONTEXT.md` salieron idénticos a los borradores aprobados, con glosario, módulos P1, P2 y P3 y 16 tareas que pasan G7. La común no sube porque salieron fallos nuevos: preguntó tres veces más por el backend que el usuario había dejado «a decidir», pidió aprobar la solicitud sin recomendación y el spec usa dos sinónimos que su glosario manda evitar. Además ofreció el plan sin preguntar antes por los bloques opcionales.
- **Repasos cortos de esos fallos, ya corregidos** (2 a 7 turnos cada uno, desde la copia del momento del fallo): bien el backend «a decidir», la aprobación de la solicitud y los bloques opcionales antes del plan. Los sinónimos siguen dependiendo del verificador: un aviso automático dio 1.703 casos en 29 specs, casi todos palabras corrientes. Falta una entrevista entera con el texto definitivo.
