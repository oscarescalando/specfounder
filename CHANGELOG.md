# CHANGELOG

Todos los cambios notables de este proyecto se documentan aquí.
El formato se basa en [Conventional Commits](https://www.conventionalcommits.org/) y el versionado sigue [SemVer](https://semver.org/lang/es/).

<!-- NEW_RELEASES -->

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
