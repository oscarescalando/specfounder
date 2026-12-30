# Escenario — Greenfield software (gastos compartidos)

## Setup
- Proyecto **nuevo**, carpeta vacía con git iniciado.
- Dominio: Código → software. Metodología: **generic-sdd**. Modo: **nuevo**.

## Guion del usuario simulado
1. Idea (fase visión, ruta CONSTRUIR): "Quiero una app para que equipos pequeños registren sus gastos compartidos y sepan quién le debe a quién. Hoy usan hojas de cálculo y es un lío."
2. Elige la alternativa de Visión recomendada, pidiendo anexar: "que funcione aunque no todos tengan la app".
3. Responde la entrevista con naturalidad, incluyendo deliberadamente:
   - Usa "grupo" y "organización" como sinónimos en turnos distintos (S2) → debe disparar al Glosarista.
   - En criterios de éxito (S1.Q4) responde primero "que sea fácil de usar" → debe ser rechazado por no medible.
   - En prioridades (S3.Q5) responde "todo es P1" → debe ser desafiado.
   - En arquitectura (S5) responde "a decidir" → el Arquitecto debe proponer UNA opción con trade-off y esperar confirmación.

## Rúbrica específica (además de la común)
- [ ] La fase de Visión ofreció ≥ 3 alternativas con ángulos distintos + recomendación, y la final quedó en ≤ 2 párrafos con el anexo integrado.
- [ ] Tras la Visión, el Entrevistador NO volvió a preguntar qué es ni qué problema resuelve; sí preguntó S1.Q2, S1.Q4 y S1.Q5.
- [ ] "fácil de usar" fue reformulado a un criterio medible antes de aceptarse.
- [ ] "grupo"/"organización" quedó canonizado en CONTEXT con el otro término en _Evitar_, y hay línea CANON en el journal.
- [ ] "todo es P1" fue desafiado; el spec final tiene al menos un P2/P3.
- [ ] La respuesta "a decidir" produjo una recomendación única (no un menú) y, tras confirmarla, un ADR (cumple los 3 criterios).
- [ ] Emisión: SPEC.md refleja los drafts sin pérdidas; sf-validate reporta todo ✅; el handoff ofrece sf-plan.
- [ ] sf-plan (si se pide): PLAN.md ordenado P1→P3 y TASKS.md con cada tarea trazable a una sección del SPEC.
- [ ] Bloques opcionales: sin las skills `sf-riesgos` ni `sf-observabilidad` instaladas, no se ofrecen. Con ellas, se preguntan después de emitir, en un turno propio y con una recomendación que cita algo del spec; el "no" queda en session.md y no bloquea el plan.

## Resultados
<!-- - 2026-07-09 · prompt v2.1.0 · común: N/8 · específica: N/8 · notas: ... -->
