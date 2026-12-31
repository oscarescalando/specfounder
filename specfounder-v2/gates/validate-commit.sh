#!/usr/bin/env bash
# validate-commit.sh — Hook PreToolUse (matcher: Bash) de SpecFounder para proyectos destino.
# Cuando Claude va a hacer un `git commit`, lo revisa antes de ejecutarlo y lo bloquea (exit 2) si:
#   1) el mensaje lleva metadatos de autoría de IA
#   2) lo que va a entrar contiene secretos
# Aquí no hay reglas: están en .githooks/validar_commits.py, las mismas que aplican los hooks de
# git (commit-msg y pre-commit). Esta capa cubre además los clones sin los hooks activados y --no-verify.
# Instalación: scripts/install-claude-code.sh --con-barrera. Requiere git y python3 en PATH.

set -uo pipefail

entrada=$(cat)

# La mayoría de las órdenes no son un commit: se despachan sin arrancar Python.
case "$entrada" in
  *git*commit*) : ;;
  *) exit 0 ;;
esac

barrera="$(dirname "${BASH_SOURCE[0]}")/../../.githooks/validar_commits.py"
if [[ ! -f "$barrera" ]]; then
  echo "BLOQUEADO: falta .githooks/validar_commits.py y sin él no puedo revisar el commit. Reinstala la barrera de SpecFounder (--con-barrera)." >&2
  exit 2
fi

# Claude Code solo se detiene con un 2: cualquier otro fallo de la revisión también debe bloquear.
printf '%s' "$entrada" | python3 "$barrera" --hook-claude || exit 2
