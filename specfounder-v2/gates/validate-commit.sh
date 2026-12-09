#!/usr/bin/env bash
# validate-commit.sh — Hook PreToolUse (matcher: Bash) de SpecFounder para proyectos destino.
# Bloquea (exit 2) cuando `git commit`:
#   1) lleva metadatos de autoría de IA en el mensaje (Co-Authored-By, Signed-off-by, "Generated with", 🤖)
#   2) el diff staged contiene secretos (claves privadas, AKIA, sk-, ghp_, xox*, JWT, .env con credenciales)
# Instalación: scripts/install-claude-code.sh --con-barrera. Requiere git y python3 en PATH.

set -uo pipefail

input=$(cat 2>/dev/null || true)

cmd=$(printf '%s' "$input" | python3 -c 'import json,sys
try:
    d=json.load(sys.stdin)
    print(d.get("tool_input",{}).get("command",""))
except Exception:
    print("")' 2>/dev/null || true)

# Solo actúa sobre git commit
case "$cmd" in
  *git[[:space:]]commit*) : ;;
  *) exit 0 ;;
esac

fail() { printf 'BLOCKED: %s\n' "$1" >&2; exit 2; }

# ── 1) Mensaje de commit: sin metadatos de autoría ──
msgs=$(printf '%s' "$cmd" | python3 -c 'import json,sys,re
cmd=sys.stdin.read()
# extrae argumentos -m y -F
parts=re.findall(r"(?:-m|--message)[= ](?:\"((?:[^\"\\\\]|\\\\.)*)\"|\x27([^\x27]*)\x27|(\S+))", cmd)
out=[]
for a,b,c in parts:
    out.append(a or b or c)
print("\n".join(out))' 2>/dev/null || true)

if [[ -n "$msgs" ]]; then
  # Mismo patrón de autoría que validar_commits.py; nombrar a Claude en el asunto no es autoría.
  if printf '%s' "$msgs" | grep -Ein 'co-authored-by|signed-off-by|generated with|🤖' >/dev/null 2>&1; then
    fail "el mensaje de commit incluye metadatos de autoría de IA (política del proyecto: sin atribución). Redáctalo como Conventional Commit en español, sin co-autoría."
  fi
fi

# ── 2) Diff staged: escaneo de secretos ──
staged=$(git diff --cached 2>/dev/null || true)
if [[ -n "$staged" ]]; then
  # excluir archivos de ejemplo y tests sintéticos del análisis de líneas añadidas
  added=$(printf '%s' "$staged" | grep -E '^\+' | grep -Ev '^\+\+\+' || true)
  if printf '%s' "$added" | grep -E '-----BEGIN (RSA |EC |OPENSSH |PGP |DSA )?PRIVATE KEY-----' >/dev/null 2>&1; then
    fail "el diff staged contiene una CLAVE PRIVADA."
  fi
  if printf '%s' "$added" | grep -E 'AKIA[0-9A-Z]{16}' >/dev/null 2>&1; then
    fail "el diff staged contiene un AWS Access Key ID."
  fi
  if printf '%s' "$added" | grep -E '(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})' >/dev/null 2>&1; then
    fail "el diff staged contiene un token de API (sk-/ghp_/xox*)."
  fi
  if printf '%s' "$added" | grep -E 'eyJhbGciOi[A-Za-z0-9_-]{20,}' >/dev/null 2>&1; then
    fail "el diff staged contiene un JWT."
  fi
  if printf '%s' "$added" | grep -Ei '^(.{0,200})(password|passwd|secret|token|pepper|api_key)["'"'"']?\s*[:=]\s*["'"'"']?[A-Za-z0-9+/_-]{16,}' >/dev/null 2>&1; then
    # tolera ejemplos documentados
    if ! printf '%s' "$added" | grep -Ei '(example|placeholder|xxxx|cambiar|<|\{\{)' >/dev/null 2>&1; then
      fail "el diff staged parece contener una credencial (password/token/pepper con valor largo). Si es falso positivo documentado, nómbralo con 'example' o placeholder."
    fi
  fi
  if printf '%s' "$staged" | grep -E '^\+\+\+ b/.*(^|/)\.env$' >/dev/null 2>&1; then
    fail "estás commiteando un archivo .env real. Solo .env.example."
  fi
fi

exit 0
