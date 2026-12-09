# Notas de versión — v2.4.0 (2026-12-09)

## 📢 Novedades
- **El ciclo ya no termina en el handoff:** 7 skills nuevas acompañan la construcción en tu proyecto — `sf-implementar`/`sf-implementar-fase` (ejecutan el plan tarea a tarea o por fases, delegando en sub-agentes), `sf-plan-corto` (carril corto para cambios chicos sin spec completo), `sf-revisar`, `sf-documentar`, `sf-retro` y `sf-crear-regla`.
- **Cada tarea con su garantía:** antes de implementar, el gate G7 (`validar_preparacion.py`, 0 tokens) comprueba que el TASKS.md traza completo contra el SPEC — cada `cubre S3.Módulo` y cada `prueba: SC-n` apuntan a algo que existe. Sin traza, no se implementa.
- **Revisión que paga el riesgo, no la costumbre:** `clasificar_riesgo.py` clasifica tu diff en SIN_RIESGO / MEDIO / ALTO (con reglas editables en `rutas-sensibles.conf`). Solo los ALTO pagan revisor de seguridad y refutador adversarial; los docs y tests no consumen sub-agentes.
- **Seis sub-agentes nuevos del ciclo destino:** implementador (sonnet), evaluador-calidad, revisor-seguridad, refutador, depurador (**sin permiso de editar**: diagnostica la causa raíz, el fix lo aplica otro) y documentador (haiku). Todos con turnos acotados para que el costo no se dispare.
- **Aprendizaje que se queda en el proyecto:** `sf-retro` destila qué el spec no vio y `sf-crear-regla` instala la convención aprendida como regla del proyecto en todos tus IDEs (CLAUDE.md/AGENTS.md, .cursor/rules) — el mismo texto en todos, para que no diverjan.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- Re-instala en tus proyectos: `./scripts/install-claude-code.sh /ruta` — ahora copia 8 scripts de gates (G1, G7, tareas, plan, riesgo, tablero, medición) y emite los 6 agentes del ciclo destino junto a los 4 de spec. Si ya instalaste antes, el instalador respeta tu `settings.json` y tus skills existentes.
- Si tu proyecto destino tiene un TASKS.md propio con otro formato, este release no lo toca: el formato literal lo define `sf-plan` al generar el plan. Ajusta tu TASKS.md al formato o usa el carril corto (`sf-plan-corto`).
- Ajusta `rutas-sensibles.conf` copiado al destino a las rutas de TU proyecto (el conf es un punto de partida genérico, sin dominio).
- `python3 scripts/validar_kit.py` debe terminar en `PASS` (ahora 162 comprobaciones).

## 👥 Contribuidores
- Ing. Oscar Lobo
