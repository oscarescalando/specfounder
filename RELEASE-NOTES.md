# Notas de versión — v2.5.0 (2026-12-09)

## 📢 Novedades
- **SpecFounder ahora funciona igual de bien fuera de Claude Code.** Una tabla de superficies declara qué soporta cada IDE (Claude Code, OpenCode, Codex, Cursor, Antigravity) y el nuevo instalador genérico le da a cada uno solo lo que puede usar — lo que no está declarado no se asume (fail-closed), y lo que pierde se te anuncia con el reemplazo concreto.
- **~0 tokens siempre-on fuera de Claude Code:** en hosts sin skills, la regla del proyecto es un puntero de ~0,4 KB que ordena leer el monolito cuando se pida trabajo de spec. Si prefieres el monolito incrustado (`--siempre`), el instalador te avisa cuando rebasa el presupuesto del host.
- **Distribución como plugin de Claude Code:** `plugin/` se genera desde las fuentes (comandos, 10 agentes, 22 skills, hooks del tablero, gates). Instalar el kit pasa a ser una línea; `validar_kit.py` vigila que el plugin nunca se desalinee de las fuentes.
- **`sf-capacidad`:** antes de implementar, el kit inventaría cómo se verifica TU proyecto (tests, lint, typecheck, CI — detectados por manifiestos, sin ejecutar nada) y fija el comando de verificación de cada tarea. Si tu proyecto no tiene tests, lo pacta contigo en vez de fingirlo.
- **Gates python3 en todos los hosts:** G1, G7, tareas, plan, riesgo, tablero, capacidad y medición viajan a cualquier IDE — son python3 plano; los corre el host o tú en el terminal.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- **Proyectos Claude Code ya instalados:** re-instala (`./scripts/install-claude-code.sh /ruta`) para recibir `capacidad.py` y la corrección de enlaces de skills (los `../persistence/…` de tus skills instaladas apuntaban a nada — este release lo arregla).
- **Otros IDEs:** `python3 scripts/instalar.py opencode|codex|cursor|antigravity <proyecto>` — verifica después con `--comprobar`. No toca nada preexistente en tu AGENTS.md o reglas.
- **Plugin:** genera/actualiza con `python3 scripts/construir_plugin.py` e instala desde el repo; si editas algo dentro de `plugin/`, `validar_kit.py` te lo va a marcar en rojo (es generado, como EMPEZAR-AQUI).
- `python3 scripts/validar_kit.py` debe terminar en `PASS` (ahora 197 comprobaciones).

## 👥 Contribuidores
- Ing. Oscar Lobo
