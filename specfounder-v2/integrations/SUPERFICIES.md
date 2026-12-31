# SUPERFICIES — qué soporta cada IDE y qué degrada SpecFounder

> **Fuente de verdad:** `scripts/superficies.py`. Esta tabla está GENERADA entre los
> marcadores; si `validar_kit.py` la marca en rojo, regenera con
> `python3 scripts/superficies.py tabla` y pégala aquí. **Fail-closed:** una capacidad
> que no está declarada en la tabla NO existe — el instalador no la asume aunque el
> host "quizá" la tenga. Para añadir un host o una capacidad: decláralo primero en
> `superficies.py`, luego actualiza esta página y las guías de `integrations/`.

## Principio (por qué así)

Cada IDE tiene su propia superficie (sub-agentes, skills, hooks, comandos, reglas
siempre-on). En vez de un instalador que "intenta de todo", cada host recibe SOLO lo que
declara soportar, y lo que pierde se anuncia en voz alta con el reemplazo concreto:

- **Sin sub-agentes** → la exploración corre por etapas en el propio hilo (el monolito ya lo define así; RENDIMIENTO §2).
- **Sin skills** → los procedimientos viven en el monolito.
- **Sin hooks** → los gates corren a mano por CLI: `python3 .specfounder/scripts/<gate>.py`.
- **Sin comandos** → se pide en lenguaje natural: «Crea el spec de este proyecto con SpecFounder v2».

Lo que viaja a TODOS los hosts: el **kit mínimo** (`specfounder-v2/monolith` + `persistence`),
los **gates deterministas** (`.specfounder/scripts/` — son python3 plano) y los **comandos**
si el host los declara.

## Presupuesto siempre-on por host

El modo puntero (default) deja la regla del host en ~0,4 KB: ordena LEER el monolito cuando
se pida trabajo de spec — 0 tokens siempre-on. Con `--siempre` se incrusta el monolito
completo (~22 KB) y se avisa si rebasa el presupuesto del host. En claude-code el
presupuesto siempre-on (skills + descripciones de agentes) lo vigila `validar_kit.py` (9,5 KB).

## La tabla

<!-- generado:inicio -->
| IDE | Sub-agentes | Skills | Comandos | Hooks | Regla siempre-on | Presupuesto | Instalador |
|---|---|---|---|---|---|---|---|
| claude-code | ✓ model/tools/maxTurns | ✓ | `.claude/commands` | 6 eventos | `—` | 9.5 KB | `scripts/install-claude-code.sh` |
| opencode | △ markdown simple | ✗ | `.opencode/command` | ✗ | `AGENTS.md` | 4.0 KB | `scripts/instalar.py opencode <proyecto>` |
| codex | ✗ | ✗ | `~/.codex/prompts` | ✗ | `AGENTS.md` | 4.0 KB | `scripts/instalar.py codex <proyecto>` |
| cursor | ✗ | ✗ | `.cursor/commands` | ✗ | `.cursor/rules/specfounder-v2.mdc` | 4.0 KB | `scripts/instalar.py cursor <proyecto>` |
| antigravity | ✗ | ✗ | `✗` | ✗ | `AGENTS.md` | 4.0 KB | `scripts/instalar.py antigravity <proyecto>` |
<!-- generado:fin -->

## Instalación y verificación

```bash
python3 scripts/instalar.py <ide> <proyecto>          # puntero (recomendado: 0 tokens siempre-on)
python3 scripts/instalar.py <ide> <proyecto> --siempre  # monolito incrustado en la regla
python3 scripts/instalar.py <ide> <proyecto> --actualizar  # sustituye el kit de una versión anterior
python3 scripts/instalar.py <ide> --comprobar <proyecto>  # drift check contra el monolito canónico
bash scripts/install-claude-code.sh <proyecto>        # claude-code: instalador completo (+ --con-barrera)
```

`--comprobar` verifica: el monolito vendido coincide con el canónico, la regla es el puntero
o el bloque canónico, y los gates están. La distribución como **plugin de Claude Code**
(`plugin/`, generado por `scripts/construir_plugin.py`) cubre el host de referencia sin
correr instalador.

## Detalle por IDE

- [claude-code.md](claude-code.md) · [opencode.md](opencode.md) · [codex.md](codex.md) · [cursor.md](cursor.md) · [antigravity.md](antigravity.md)
