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
#   3. Genera los sub-agentes NO interactivos (los 10 de emit_agent, más abajo) en
#      <proyecto>/.claude/agents/ con su frontmatter y modelo por rol.
#      (Los roles interactivos — entrevistador, visión, glosarista, arquitecto — NO son
#      sub-agentes: los ejecuta el hilo principal vía /iniciar. Ver integrations/claude-code.md.)
#   4. Copia las skills sf-* a <proyecto>/.claude/skills/ ajustando rutas.
#   5. Añade un puntero en el CLAUDE.md del proyecto (si no existe ya).

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO_DIR/specfounder-v2"
CON_BARRERA=0
TARGET=""
for a in "$@"; do
  case "$a" in
    --con-barrera) CON_BARRERA=1 ;;
    *) TARGET="${TARGET:-$a}" ;;
  esac
done

if [[ -z "$TARGET" || ! -d "$TARGET" ]]; then
  echo "Uso: $0 /ruta/al/proyecto-objetivo [--con-barrera]  (--con-barrera instala la doble barrera de commits)" >&2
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
# Scripts deterministas (0 tokens): guardar y retomar la sesión, G1, tablero vivo, medición de sesiones y ciclo destino
# (tareas/plan/riesgo/G7), con self-test verificable.
mkdir -p "$REF/scripts"
for s in validar_spec.py medir_sesiones.py tablero.py tareas.py plan.py clasificar_riesgo.py validar_preparacion.py riesgos.py observabilidad.py capacidad.py programa.py sesion.py spec_html.py; do
  cp "$REPO_DIR/scripts/$s" "$REF/scripts/$s"
done
# Las reglas de riesgo del kit se renuevan enteras: las que el proyecto añadió a su copia pasan antes a .specfounder/.
CONF_RIESGO="$REF/scripts/rutas-sensibles.conf"
if [[ -f "$CONF_RIESGO" ]]; then
  python3 "$REPO_DIR/scripts/clasificar_riesgo.py" --conservar "$CONF_RIESGO" "$TARGET"
fi
cp "$REPO_DIR/scripts/rutas-sensibles.conf" "$CONF_RIESGO"
echo "  ✓ Referencia → .claude/specfounder/ (incluye scripts de gates con --self-test)"

# 2. Comandos ------------------------------------------------------------------
mkdir -p "$TARGET/.claude/commands"
for cmd in iniciar retomar ayuda; do
  # Reapunta las rutas del repo a la copia instalada.
  sed 's|specfounder-v2/|.claude/specfounder/|g' \
    "$SRC/comandos/${cmd}.claude-code.md" > "$TARGET/.claude/commands/${cmd}.md"
done
# /ayuda necesita AYUDA.md accesible en el proyecto.
cp "$REPO_DIR/AYUDA.md" "$REF/AYUDA.md"
echo "  ✓ Comandos /iniciar /retomar /ayuda → .claude/commands/"

# 3. Sub-agentes no interactivos ----------------------------------------------
mkdir -p "$TARGET/.claude/agents"

emit_agent() { # $1=name $2=model $3=tools $4=maxTurns $5=description $6=source-file
  {
    printf -- '---\nname: %s\ndescription: %s\nmodel: %s\ntools: %s\nmaxTurns: %s\n---\n\n' "$1" "$5" "$2" "$3" "$4"
    # Un agente se ejecuta desde la raíz del proyecto: sus ../ apuntan a la copia del kit.
    sed -E 's,\.\./(persistence|domains|methodologies|skills|agents),.claude/specfounder/\1,g' "$SRC/agents/$6"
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

emit_agent "sf-analista-riesgos" "inherit" "Read, Grep, Glob, Write, Edit, Bash" "40" \
  "Analista de riesgos de SpecFounder: escribe el borrador de RIESGOS.md desde un spec emitido, con controles comprobables. Lo lanza sf-riesgos." \
  "analista-riesgos.md"

emit_agent "sf-emitter" "haiku" "Read, Grep, Glob, Write, Edit, Bash" "50" \
  "Adaptador/Emisor de SpecFounder. Compila el spec neutral a la metodología destino con su formato literal y genera el handoff." \
  "emitter.md"

emit_agent "sf-cronista" "haiku" "Bash" "6" \
  "Cronista del tablero de SpecFounder. Redacta el resumen del tablero (≤ 6 líneas) para quien vuelve tras una pausa; no recibe la conversación." \
  "cronista.md"

# Agentes del ciclo destino (post-handoff): los lanza sf-implementar/sf-revisar/sf-documentar.
emit_agent "sf-implementador" "sonnet" "Read, Grep, Glob, Write, Edit, Bash" "45" \
  "Implementador del ciclo destino: ejecuta UNA tarea TG-n con su verificación y devuelve informe; no marca ni commitea. Lo lanzan sf-implementar y sf-implementar-fase." \
  "implementador.md"

emit_agent "sf-evaluador-calidad" "inherit" "Read, Grep, Glob, Bash" "30" \
  "Evaluador de calidad del ciclo destino (solo lectura): revisa un diff contra los criterios SC y devuelve hallazgos con evidencia archivo:línea. Lo lanza sf-revisar." \
  "evaluador-calidad.md"

emit_agent "sf-revisor-seguridad" "inherit" "Read, Grep, Glob, Bash" "30" \
  "Revisor de seguridad del ciclo destino (solo lectura): secretos, inyección, autorización y validación de entrada, cada hallazgo con su escenario de explotación. Lo lanza sf-revisar en nivel ALTO." \
  "revisor-seguridad.md"

emit_agent "sf-refutador" "sonnet" "Read, Grep, Glob, Bash" "20" \
  "Refutador adversarial del ciclo destino (solo lectura): intenta romper un cambio ya revisado con máximo 3 ataques desarrollados. Lo lanza sf-revisar en nivel ALTO." \
  "refutador.md"

emit_agent "sf-depurador" "sonnet" "Read, Grep, Glob, Bash" "40" \
  "Depurador del ciclo destino (sin Write/Edit): llega a la causa raíz de un fallo y propone el fix mínimo; el fix lo aplica otro. Lo lanzan sf-implementar y sf-implementar-fase." \
  "depurador.md"

emit_agent "sf-documentador" "haiku" "Read, Grep, Glob, Bash" "25" \
  "Documentador del ciclo destino: propone parches mínimos de docs para el alcance de una fase/release; nada inventado fuera del diff. Lo lanza sf-documentar." \
  "documentador.md"

echo "  ✓ Sub-agentes sf-explorer (sonnet, 40T) · sf-verifier (inherit, 40T) · sf-analista-riesgos (inherit, 40T) · sf-emitter (haiku, 50T) · sf-cronista (haiku, 6T) → .claude/agents/"
echo "  ✓ Ciclo destino: sf-implementador (sonnet, 45T) · sf-evaluador-calidad (inherit, 30T) · sf-revisor-seguridad (inherit, 30T) · sf-refutador (sonnet, 20T) · sf-depurador (sonnet, 40T) · sf-documentador (haiku, 25T) → .claude/agents/"

# 4. Skills ----------------------------------------------------------------------
mkdir -p "$TARGET/.claude/skills"
for d in "$SRC"/skills/*/; do
  name="$(basename "$d")"
  mkdir -p "$TARGET/.claude/skills/$name"
  # Reapunta los ../ y ../../ a piezas del kit (persistence, domains, methodologies, agents,
  # RENDIMIENTO.md) a la copia en .claude/specfounder/ (desde .claude/skills/<skill>/).
  # Los ../ a otra skill hermana no se tocan (las skills viajan juntas). El 1er regla va ANTES:
  # resuelve ../../pieza; la 2ª los ../ simples, sin tocar el resultado de la 1ª.
  sed -E -e 's,\.\./\.\./(persistence|domains|methodologies|agents|RENDIMIENTO\.md),../../specfounder/\1,g' \
         -e 's,\.\./(persistence|domains|methodologies|agents|RENDIMIENTO\.md),../../specfounder/\1,g' \
         "$d/SKILL.md" > "$TARGET/.claude/skills/$name/SKILL.md"
  [[ -d "$d/references" ]] && cp -R "$d/references" "$TARGET/.claude/skills/$name/"
done
# Skills retiradas en versiones anteriores: se quitan solo si son las del kit (sf-explore, v2.6.0).
if grep -q "delegada en sf-map" "$TARGET/.claude/skills/sf-explore/SKILL.md" 2>/dev/null; then
  rm -f "$TARGET/.claude/skills/sf-explore/SKILL.md"
  rmdir "$TARGET/.claude/skills/sf-explore" 2>/dev/null || true
  echo "  ↷ sf-explore retirada (la sustituye sf-map)"
fi
echo "  ✓ Skills sf-* → .claude/skills/"

# 4b. Hooks del tablero vivo + (opcional) barrera de commits -------------------
# El tablero se alimenta solo desde los hooks (0 tokens del hilo), que además avisan al hilo si la última
# respuesta del usuario no se ha guardado. Si ya hay settings.json,
# no lo tocamos: instruye qué bloque añadir (mezclar settings del usuario sin leerlo es arriesgado).
SETTINGS="$TARGET/.claude/settings.json"
SETTINGS_PREEXISTENTE=0
[[ -f "$SETTINGS" ]] && SETTINGS_PREEXISTENTE=1
# Un hook se ejecuta en la carpeta en la que esté Claude, no siempre en la raíz: sus rutas parten de
# CLAUDE_PROJECT_DIR, que Claude Code define al lanzarlo. Escritas como van en el JSON (\" incluidas).
TABLERO_HOOK='python3 \"${CLAUDE_PROJECT_DIR}\"/.claude/specfounder/scripts/tablero.py hook'
BARRERA_HOOK='bash \"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/validate-commit.sh'
if [[ "$SETTINGS_PREEXISTENTE" == 1 ]]; then
  # Hasta la v2.7.0 se instalaban con rutas relativas, que fallan fuera de la raíz. Se corrigen esos
  # dos textos exactos; el resto del archivo es del usuario y no se toca.
  python3 - "$SETTINGS" "$TABLERO_HOOK" "$BARRERA_HOOK" <<'PYEOF'
import sys
ruta, tablero, barrera = sys.argv[1:]
with open(ruta, encoding="utf-8", newline="") as f:
    antes = f.read()
ahora = antes.replace('"python3 .claude/specfounder/scripts/tablero.py hook"', f'"{tablero}"')
ahora = ahora.replace('"bash .claude/hooks/validate-commit.sh"', f'"{barrera}"')
if ahora != antes:
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        f.write(ahora)
    print("  ✓ Hooks de una versión anterior corregidos en settings.json (fallaban fuera de la raíz del proyecto)")
PYEOF
fi
if [[ -f "$SETTINGS" ]] && grep -q "tablero.py hook" "$SETTINGS"; then
  echo "  ↷ Hooks del tablero ya presentes en settings.json (sin cambios)"
elif [[ -f "$SETTINGS" ]]; then
  cat <<EOF
  ⚠ settings.json ya existe y no tiene el tablero. Añade manualmente dentro de "hooks":
    "SessionStart":       [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "UserPromptSubmit":   [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "PreToolUse":         [{ "matcher": "Agent|Task|AskUserQuestion", "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "PostToolUse":        [{ "matcher": "AskUserQuestion|Skill|Write|Edit|NotebookEdit|TodoWrite|TaskCreate|TaskUpdate", "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "SubagentStop":       [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "Stop":               [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
    "PreCompact":         [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
EOF
else
  cat > "$SETTINGS" <<EOF
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "PreToolUse":       [{ "matcher": "Agent|Task|AskUserQuestion", "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "PostToolUse":      [{ "matcher": "AskUserQuestion|Skill|Write|Edit|NotebookEdit|TodoWrite|TaskCreate|TaskUpdate", "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "SubagentStop":     [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }],
    "PreCompact":       [{ "hooks": [{ "type": "command", "command": "$TABLERO_HOOK" }] }]
  }
}
EOF
  echo "  ✓ Hooks del tablero vivo, del control de contexto y del aviso de guardado → .claude/settings.json"
fi

# 4c. Doble barrera de commits (opcional --con-barrera) ------------------------
# Capa 1: hooks de git, valen para cualquier persona o herramienta. commit-msg valida el mensaje
# (Conventional Commits + sin atribución de IA) y pre-commit busca secretos en lo que de verdad entra.
# Capa 2: hook PreToolUse, que comprueba ambas cosas antes de que Claude ejecute el commit.
instalar_hook_git() { # $1=nombre del hook $2=argumento para validar_commits.py
  local hook="$TARGET/.githooks/$1"
  local llamada="python3 \"\$(dirname \"\$0\")/validar_commits.py\" $2 || exit 1"
  if [[ ! -f "$hook" ]]; then
    printf '#!/usr/bin/env bash\n%s\n' "$llamada" > "$hook"
    chmod +x "$hook"
  elif ! grep -q "validar_commits.py" "$hook"; then
    echo "  ⚠ .githooks/$1 ya existía y no se toca. Para que la barrera actúe, añádele esta línea:"
    echo "    $llamada"
  fi
}

BARRERA_INSTALADA=0
if [[ "$CON_BARRERA" == 1 ]]; then
  if [[ ! -d "$TARGET/.git" ]]; then
    echo "  ⚠ --con-barrera: $TARGET no es un repo git; salta la barrera (ejecuta git init antes si la quieres)"
  else
    mkdir -p "$TARGET/.githooks" "$TARGET/.claude/hooks"
    cp "$SRC/gates/validar_commits.py" "$TARGET/.githooks/validar_commits.py"
    instalar_hook_git commit-msg '"$1"'
    instalar_hook_git pre-commit --contenido
    (cd "$TARGET" && git config core.hooksPath .githooks)
    cp "$SRC/gates/validate-commit.sh" "$TARGET/.claude/hooks/validate-commit.sh"
    chmod +x "$TARGET/.claude/hooks/validate-commit.sh"
    if grep -q "validate-commit.sh" "$SETTINGS"; then
      echo "  ↷ Hook de barrera ya presente en settings.json (sin cambios)"
    elif [[ "$SETTINGS_PREEXISTENTE" == 0 ]]; then
      # settings.json lo creó este instalador hace un momento: fusiona el hook de barrera
      python3 - "$SETTINGS" "$BARRERA_HOOK" <<'PYEOF'
import json, sys
s = json.loads(open(sys.argv[1], encoding="utf-8").read())
s.setdefault("hooks", {}).setdefault("PreToolUse", []).append(
    {"matcher": "Bash", "hooks": [{"type": "command", "command": json.loads(f'"{sys.argv[2]}"')}]})
open(sys.argv[1], "w", encoding="utf-8").write(json.dumps(s, indent=2, ensure_ascii=False))
PYEOF
      echo "  ✓ Hook PreToolUse de barrera añadido a settings.json"
    else
      echo "  ⚠ settings.json preexistente: añade manualmente a hooks → PreToolUse:"
      echo "    { \"matcher\": \"Bash\", \"hooks\": [{ \"type\": \"command\", \"command\": \"$BARRERA_HOOK\" }] }"
    fi
    if python3 "$TARGET/.githooks/validar_commits.py" --self-test >/dev/null; then
      echo "  ✓ Doble barrera de commits instalada (commit-msg + pre-commit + PreToolUse; self-test en verde)"
    else
      echo "  ⚠ La barrera se ha copiado, pero su self-test falla: no te fíes de ella hasta corregirlo" >&2
    fi
    BARRERA_INSTALADA=1
    echo "    Política de commits del proyecto: Conventional Commits en español, SIN atribución de IA."
    echo "    git no copia esta configuración al clonar: en cada clon, git config core.hooksPath .githooks"
  fi
elif [[ -f "$TARGET/.githooks/validar_commits.py" ]] && ! cmp -s "$SRC/gates/validar_commits.py" "$TARGET/.githooks/validar_commits.py"; then
  echo "  ⚠ La barrera de commits de este proyecto es de otra versión: actualízala repitiendo con --con-barrera"
fi

# 5. Puntero en CLAUDE.md --------------------------------------------------------
CLAUDE_MD="$TARGET/CLAUDE.md"
if ! grep -q "SpecFounder v2" "$CLAUDE_MD" 2>/dev/null; then
  cat >> "$CLAUDE_MD" <<'EOF'

## SpecFounder v2
Para crear o retomar el spec de este proyecto usa `/iniciar` (o `/retomar`). El estado de la
sesión vive en `.specfounder/`. La sesión la conduce el hilo principal (coordinator); los
sub-agentes `sf-*` hacen solo el trabajo que no dialoga. Proyecto grande: `.specfounder/PROGRAMA.md`.
Referencia completa: `.claude/specfounder/`.
EOF
  echo "  ✓ Puntero añadido a CLAUDE.md"
else
  echo "  ↷ CLAUDE.md ya tiene el puntero (sin cambios)"
fi
if [[ "$BARRERA_INSTALADA" == 1 && -f "$CLAUDE_MD" ]] && ! grep -q "sin atribución de IA" "$CLAUDE_MD"; then
  cat >> "$CLAUDE_MD" <<'EOF'

### Commits (política con doble barrera instalada)
Conventional Commits en español (`tipo(alcance)?: descripción`), **sin atribución de IA**
(ni `Co-Authored-By` ni «Generated with»). La barrera instalada (`.githooks/commit-msg`,
`.githooks/pre-commit` y un hook PreToolUse) bloquea el mensaje inválido y los secretos.
En cada clon nuevo se activa con `git config core.hooksPath .githooks`.
EOF
  echo "  ✓ Política de commits añadida a CLAUDE.md"
fi

echo "✅ Listo. Abre Claude Code en $TARGET y escribe /iniciar"
