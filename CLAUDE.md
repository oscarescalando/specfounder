# CLAUDE.md — Guía para trabajar en este repo

Este repositorio es **SpecFounder**: un sistema de prompts/agentes para construir la capa de fundación del spec (SDD). No hay código ejecutable de producto — el "código" son archivos markdown de prompts, skills y adaptadores, más los scripts de soporte en `scripts/` (todos con `--self-test`).

## Regla nº1 — Fuente canónica y copias generadas

- La fuente canónica del prompt portable es `specfounder-v2/monolith/specfounder-v2.monolith.md`.
- `EMPEZAR-AQUI.md` contiene una **copia generada** de ese prompt: **no la edites a mano**. Edita el monolito y ejecuta `./scripts/build-empezar-aqui.sh`.
- El comportamiento multi-agente vive en `specfounder-v2/core/coordinator.md` + `specfounder-v2/agents/`. Si cambias una regla de comportamiento, cámbiala en **coordinator + monolito** (y regenera EMPEZAR-AQUI); son paridad deliberada.

## Arquitectura

- **Hilo principal** (coordinator/monolito): conduce la sesión con "sombreros" interactivos — Entrevistador, Generador de Visión, Glosarista, Arquitecto/ADR. Estos NO son sub-agentes (un sub-agente no puede conversar con el usuario).
- **Sub-agentes batch** (definiciones en `specfounder-v2/agents/` y `plugin/agents/`): `explorer` (×N en paralelo, orquestados por la skill `sf-map`), `verifier` (`sf-verify`), `emitter` (`sf-emit`) y, desde v2.4, los del ciclo destino: `implementador`, `depurador`, `evaluador-calidad`, `refutador`, `revisor-seguridad`, `documentador`, `cronista`.
- **Memoria persistente** (`specfounder-v2/persistence/STATE-SCHEMA.md`): `session.md` = cursor mínimo; `journal.md` = histórico solo-append (los escribe los dos `scripts/sesion.py guardar`); `SYSTEM-MAP.md` = mapa brownfield con evidencia `archivo:línea`.

## Convenciones

- Todo el contenido en **español**.
- Commits en formato [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`…) — el changelog se agrupa por tipo.
- **CI solo en local, sin GitHub Actions:** `.githooks/pre-push` ejecuta `validar_kit.py` sobre el último commit de cada rama o etiqueta que se sube y detiene el push si falla. Se activa una vez por clon: `git config core.hooksPath .githooks`.
- Versionado SemVer; la versión vigente se marca en README (bloque `VERSION:START/END`), CHANGELOG.md y RELEASE-NOTES.md.
- Los comandos de `specfounder-v2/comandos/*.md` (variantes por IDE: claude-code, opencode, codex, cursor) llevan **frontmatter como lo primero del archivo** (los comentarios HTML van después del frontmatter, nunca antes).
- **Anatomía de skill** (`specfounder-v2/skills/ANATOMIA.md`): `name` = carpeta, descripción ≤ 300 caracteres con su trigger ("Úsala cuando…"), objetivo ≤ 80 líneas (tope duro 120), convenciones en `references/` enlazadas, lo determinista en `scripts/`. La aplica `validar_kit.py`.
- **Catálogo autogenerado:** `specfounder-v2/REFERENCIA.md` se genera con `python3 scripts/generar_referencia.py` (bloque `<!-- generado:inicio/fin -->`; el índice manual no se toca). No lo edites a mano.

## Al cambiar el comportamiento del agente

1. Edita `core/coordinator.md` y `monolith/` (paridad).
2. Regenera EMPEZAR-AQUI: `./scripts/build-empezar-aqui.sh`.
3. Si el cambio toca persistencia, actualiza `persistence/STATE-SCHEMA.md` + plantillas + skills `sf-checkpoint`/`sf-resume`.
4. Revisa los escenarios de `evals/` y ajústalos si el comportamiento esperado cambió.
5. Actualiza README si cambia algo visible para el usuario.
6. Si tocaste skills, agentes, comandos o scripts: `python3 scripts/generar_referencia.py` (catálogo) y `python3 scripts/validar_kit.py` (versión, presupuesto always-on ≤ 9,5 KB, paridad coordinator↔monolito, EMPEZAR-AQUI al día, topes de tamaño). Debe terminar en `PASS`.
