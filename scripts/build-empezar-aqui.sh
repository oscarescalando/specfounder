#!/usr/bin/env bash
# build-empezar-aqui.sh — regenera el bloque de prompt de EMPEZAR-AQUI.md
# desde la fuente canónica (specfounder-v2/monolith/specfounder-v2.monolith.md).
#
# Uso:  ./scripts/build-empezar-aqui.sh
#
# EMPEZAR-AQUI.md contiene una copia del prompt portable entre los marcadores
# `=== INICIO ===` y `=== FIN ===`. Este script la sustituye por el contenido
# actual del bloque de código del monolito, de modo que nunca haya drift entre
# la fuente canónica y la copia para principiantes.

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MONOLITH="$REPO_DIR/specfounder-v2/monolith/specfounder-v2.monolith.md"
TARGET="$REPO_DIR/EMPEZAR-AQUI.md"
TMP="$(mktemp)"

# 1. Extrae el contenido del bloque de código del monolito (entre la primera
#    línea ``` y la última ```).
PROMPT="$(awk '
  /^```$/ { if (!inside) { inside=1; next } else { inside=0; next } }
  inside { print }
' "$MONOLITH")"

if [[ -z "$PROMPT" ]]; then
  echo "ERROR: no se encontró el bloque de prompt en $MONOLITH" >&2
  exit 1
fi

# 2. Sustituye el contenido entre los marcadores en EMPEZAR-AQUI.md.
#    Los marcadores deben ocupar la línea COMPLETA (las menciones entre backticks
#    en el texto explicativo no cuentan).
export PROMPT
awk '
  /^=== INICIO ===$/ { print; printf "%s\n", ENVIRON["PROMPT"]; skipping=1; next }
  /^=== FIN ===$/    { skipping=0 }
  !skipping { print }
' "$TARGET" > "$TMP"

mv "$TMP" "$TARGET"
echo "✅ EMPEZAR-AQUI.md regenerado desde el monolito canónico."
