# CLAUDE.md — Guía para trabajar en este repo

Este repositorio es **SpecFounder**: un sistema de prompts/agentes para construir la capa de fundación del spec (SDD). No hay código ejecutable de producto — el "código" son archivos markdown de prompts, skills y adaptadores, más dos scripts de soporte en `scripts/`.

## Regla nº1 — Fuente canónica y copias generadas

- La fuente canónica del prompt portable es `specfounder-v2/monolith/specfounder-v2.monolith.md`.
- `EMPEZAR-AQUI.md` contiene una **copia generada** de ese prompt: **no la edites a mano**. Edita el monolito y ejecuta `./scripts/build-empezar-aqui.sh`.
- El comportamiento multi-agente vive en `specfounder-v2/core/coordinator.md` + `specfounder-v2/agents/`. Si cambias una regla de comportamiento, cámbiala en **coordinator + monolito** (y regenera EMPEZAR-AQUI); son paridad deliberada.

## Arquitectura (v2.1)

- **Hilo principal** (coordinator/monolito): conduce la sesión con "sombreros" interactivos — Entrevistador, Generador de Visión, Glosarista, Arquitecto/ADR. Estos NO son sub-agentes (un sub-agente no puede conversar con el usuario).
- **Sub-agentes batch**: `explorer` (×N en paralelo, orquestados por la skill `sf-map`), `verifier` (`sf-verify`), `emitter` (`sf-emit`).
- **Memoria persistente** (`specfounder-v2/persistence/STATE-SCHEMA.md`): `session.md` = cursor mínimo que se reescribe entero; `journal.md` = histórico solo-append; `SYSTEM-MAP.md` = mapa brownfield con evidencia `archivo:línea`.

## Convenciones

- Todo el contenido en **español**.
- Commits en formato [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`…) — el changelog se agrupa por tipo.
- Versionado SemVer; la versión vigente se marca en README (bloque `VERSION:START/END`), CHANGELOG.md y RELEASE-NOTES.md.
- Los comandos de `specfounder-v2/comandos/*.md` para Claude Code/OpenCode llevan **frontmatter como lo primero del archivo** (los comentarios HTML van después del frontmatter, nunca antes).

## Al cambiar el comportamiento del agente

1. Edita `core/coordinator.md` y `monolith/` (paridad).
2. Regenera EMPEZAR-AQUI: `./scripts/build-empezar-aqui.sh`.
3. Si el cambio toca persistencia, actualiza `persistence/STATE-SCHEMA.md` + plantillas + skills `sf-checkpoint`/`sf-resume`.
4. Revisa los escenarios de `evals/` y ajústalos si el comportamiento esperado cambió.
5. Actualiza README si cambia algo visible para el usuario.
