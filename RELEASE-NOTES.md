# Notas de versión — v2.1.0 (2026-07-09)

## 📢 Novedades
- **Brownfield de verdad:** `sf-map` mapea sistemas existentes con exploradores en paralelo y evidencia `archivo:línea`; `sf-verify` refuta inferencias antes de que lleguen al spec; la entrevista confirma por lotes (~40 → ~12-15 turnos).
- **Ciclo completo:** `sf-validate` comprueba el spec y el formato del destino; `sf-plan` conecta el spec con el plan de trabajo (`/speckit.plan`, `/opsx:propose` o `PLAN.md`/`TASKS.md`); `sf-drift` mantiene el spec vivo con re-spec dirigido por diff.
- **Compatibilidad al día:** adaptadores reescritos contra el OpenSpec actual (workflow `/opsx`, formato Requirement/Scenario con SHALL, `openspec validate`) y la plantilla oficial de GitHub Spec-Kit (stories P1-P3, `FR-NNN`, `SC-NNN`, Given/When/Then).
- **Entrevista más completa:** criterios de éxito medibles, fuera de alcance explícito, prioridades P1/P2/P3 y supuestos.
- **Más barato por diseño:** arquitectura invertida (el código crudo nunca entra al hilo de la entrevista), journal solo-append + cursor mínimo, carga perezosa.
- **Instalación en un paso** para Claude Code: `./scripts/install-claude-code.sh /ruta/al/proyecto`.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- Si instalaste los comandos (`/iniciar`, `/retomar`, `/ayuda`), vuelve a copiarlos desde `specfounder-v2/comandos/` — **cambió el formato** (el frontmatter ahora va primero) y el texto del cargador.
- En Claude Code, lo más simple es re-instalar con `./scripts/install-claude-code.sh`.
- Las sesiones v2.0 en curso se retoman igual; el agente creará `journal.md` en el primer checkpoint y migrará el log de decisiones del `session.md` antiguo.

## 👥 Contribuidores
- Ing. Oscar Lobo
