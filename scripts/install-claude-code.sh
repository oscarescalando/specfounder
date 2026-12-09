#!/usr/bin/env bash
# install-claude-code.sh — instala SpecFounder v2 en un proyecto para Claude Code.
#
# Uso:
#   ./scripts/install-claude-code.sh /ruta/al/proyecto-objetivo
#
# Qué hace:
#   1. Copia el material de referencia (core, agents, monolith, domains, methodologies,
#      persistence, RENDIMIENTO.md) a <proyecto>/.claude/specfounder/ conservando la
#      estructura interna (así las rutas relativas ../ siguen funcionando).
#   2. Genera los comandos /iniciar, /retomar y /ayuda en <proyecto>/.claude/commands/
#      apuntando a esa copia.
#   3. Genera los sub-agentes NO interactivos (sf-explorer, sf-verifier, sf-emitter) en
#      <proyecto>/.claude/agents/ con su frontmatter y modelo por rol.
#      (Los roles interactivos — entrevistador, visión, glosarista, arquitecto — NO son
#      sub-agentes: los ejecuta el hilo principal vía /iniciar. Ver integrations/claude-code.md.)
#   4. Copia las skills sf-* a <proyecto>/.claude/skills/ ajustando rutas.
#   5. Añade un puntero en el CLAUDE.md del proyecto (si no existe ya).

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO_DIR/specfounder-v2"
TARGET="${1:-}"

if [[ -z "$TARGET" || ! -d "$TARGET" ]]; then
  echo "Uso: $0 /ruta/al/proyecto-objetivo (el directorio debe existir)" >&2
  exit 1
fi
TARGET="$(cd "$TARGET" && pwd)"

echo "▶ Instalando SpecFounder v2 en: $TARGET"

# 1. Material de referencia ----------------------------------------------------
REF="$TARGET/.claude/specfounder"
mkdir -p "$REF"
cp -R "$SRC/core" "$SRC/agents" "$SRC/monolith" "$SRC/domains" \
      "$SRC/methodologies" "$SRC/persistence" "$REF/"
cp "$SRC/RENDIMIENTO.md" "$REF/"
echo "  ✓ Referencia → .claude/specfounder/"

# 2. Comandos ------------------------------------------------------------------
mkdir -p "$TARGET/.claude/commands"
for cmd in iniciar retomar ayuda; do
  # Reapunta las rutas del repo a la copia instalada.
  sed 's|specfounder-v2/|.claude/specfounder/|g' \
    "$SRC/comandos/${cmd}.claude-code.md" > "$TARGET/.claude/commands/${cmd}.md"
done
# /ayuda necesita AYUDA.md accesible en el proyecto.
cp "$REPO_DIR/AYUDA.md" "$REF/AYUDA.md"
sed -i '' 's|el archivo AYUDA.md de este proyecto|el archivo .claude/specfounder/AYUDA.md|' \
  "$TARGET/.claude/commands/ayuda.md" 2>/dev/null || \
sed -i 's|el archivo AYUDA.md de este proyecto|el archivo .claude/specfounder/AYUDA.md|' \
  "$TARGET/.claude/commands/ayuda.md"
echo "  ✓ Comandos /iniciar /retomar /ayuda → .claude/commands/"

# 3. Sub-agentes no interactivos ----------------------------------------------
mkdir -p "$TARGET/.claude/agents"

emit_agent() { # $1=name $2=model $3=tools $4=maxTurns $5=description $6=source-file
  {
    printf -- '---\nname: %s\ndescription: %s\nmodel: %s\ntools: %s\nmaxTurns: %s\n---\n\n' "$1" "$5" "$2" "$3" "$4"
    cat "$SRC/agents/$6"
  } > "$TARGET/.claude/agents/$1.md"
}

# maxTurns acota el coste cuadrático de un sub-agente (RENDIMIENTO.md §8): al llegar al tope,
# el harness devuelve el informe parcial y el hilo decide si relanzar con un encargo más acotado.
emit_agent "sf-explorer" "sonnet" "Read, Grep, Glob, Bash" "40" \
  "Explorador de dimensión de SpecFounder (solo lectura). Lo lanza sf-map en paralelo; devuelve afirmaciones con evidencia archivo:línea." \
  "explorer.md"

emit_agent "sf-verifier" "inherit" "Read, Grep, Glob, Bash" "40" \
  "Verificador adversarial de SpecFounder (solo lectura). Intenta refutar inferencias del SYSTEM-MAP y hace la pasada anti-contradicciones del spec." \
  "verifier.md"

emit_agent "sf-emitter" "haiku" "Read, Grep, Glob, Write, Edit, Bash" "50" \
  "Adaptador/Emisor de SpecFounder. Compila el spec neutral a la metodología destino con su formato literal y genera el handoff." \
  "emitter.md"

echo "  ✓ Sub-agentes sf-explorer (sonnet, 40T) · sf-verifier (inherit, 40T) · sf-emitter (haiku, 50T) → .claude/agents/"

# 4. Skills ----------------------------------------------------------------------
mkdir -p "$TARGET/.claude/skills"
for d in "$SRC"/skills/*/; do
  name="$(basename "$d")"
  mkdir -p "$TARGET/.claude/skills/$name"
  # Reapunta ../../ (raíz de specfounder-v2) a ../../specfounder/ (desde .claude/skills/<skill>/)
  sed 's|\.\./\.\./|../../specfounder/|g' "$d/SKILL.md" > "$TARGET/.claude/skills/$name/SKILL.md"
done
echo "  ✓ Skills sf-* → .claude/skills/"

# 5. Puntero en CLAUDE.md --------------------------------------------------------
CLAUDE_MD="$TARGET/CLAUDE.md"
if ! grep -q "SpecFounder v2" "$CLAUDE_MD" 2>/dev/null; then
  cat >> "$CLAUDE_MD" <<'EOF'

## SpecFounder v2
Para crear o retomar el spec de este proyecto usa `/iniciar` (o `/retomar`). El estado de la
sesión vive en `.specfounder/`. La sesión la conduce el hilo principal (coordinator); los
sub-agentes `sf-explorer`/`sf-verifier`/`sf-emitter` hacen solo el trabajo batch.
Referencia completa: `.claude/specfounder/`.
EOF
  echo "  ✓ Puntero añadido a CLAUDE.md"
else
  echo "  ↷ CLAUDE.md ya tiene el puntero (sin cambios)"
fi

echo "✅ Listo. Abre Claude Code en $TARGET y escribe /iniciar"
