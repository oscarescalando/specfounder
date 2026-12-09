#!/usr/bin/env python3
"""validar_commits.py — Barrera de commits de SpecFounder (mensajes limpios + sin atribución de IA).

Modos:
  validar_commits.py <archivo-mensaje>     # hook commit-msg: valida el mensaje
  validar_commits.py --rango BASE..HEAD    # CI: valida los commits del rango, sin los de merge
  validar_commits.py --self-test           # verificación P0 de instalación

Reglas del mensaje (Conventional Commits en español, política del proyecto destino):
  tipo(alcance)?: descripción
  - tipo en: feat fix refactor perf test docs security chore
  - descripción: minúscula inicial, sin punto final, <=72 chars, no vacía
  - sin metadatos de autoría de IA (Co-Authored-By, Signed-off-by, "Generated with", 🤖) — política adoptada por el proyecto destino
El patrón de autoría es el mismo del hook validate-commit.sh (misma plantilla única;
nunca copies divergentes). Se instala con scripts/install-claude-code.sh --con-barrera.
"""
from __future__ import annotations

import re
import subprocess
import sys

TIPOS = {"feat", "fix", "refactor", "perf", "test", "docs", "security", "chore"}
PATRON = re.compile(r"^(feat|fix|refactor|perf|test|docs|security|chore)(\([a-z0-9_.-]+\))?: (.+)$")
AUTORIA = re.compile(r"co-authored-by|signed-off-by|generated with|🤖", re.IGNORECASE)
# hash, padres y mensaje de cada commit; \x1e separa commits y \x00 sus tres campos
FORMATO_LOG = "%H%x00%P%x00%B%x1e"


def validar_mensaje(msg: str) -> list[str]:
    errores: list[str] = []
    subject = msg.splitlines()[0].strip() if msg.strip() else ""
    if not subject:
        return ["mensaje vacío"]
    m = PATRON.match(subject)
    if not m:
        errores.append(
            f"formato inválido: '{subject[:60]}' → se espera 'tipo(alcance)?: descripción' "
            f"con tipo en {sorted(TIPOS)}"
        )
    else:
        desc = m.group(3)
        if desc[0].isupper():
            errores.append("la descripción inicia con mayúscula (usar minúscula)")
        if desc.endswith("."):
            errores.append("la descripción termina en punto (quitarlo)")
        if len(subject) > 72:
            errores.append(f"asunto de {len(subject)} chars (máx 72)")
    if AUTORIA.search(msg):
        errores.append("el mensaje contiene metadatos de autoría de IA (política del proyecto: sin atribución)")
    return errores


def commits_a_validar(raw: str) -> list[tuple[str, str]]:
    """(hash, mensaje) de cada commit de la salida de `git log`, sin los de merge.

    Un commit de merge tiene dos padres o más y su mensaje lo escribe git, no la persona.
    """
    salida: list[tuple[str, str]] = []
    for registro in raw.split("\x1e"):
        if not registro.strip():
            continue
        _hash, _, resto = registro.partition("\x00")
        padres, _, cuerpo = resto.partition("\x00")
        if len(padres.split()) > 1:
            continue
        salida.append((_hash.strip(), cuerpo))
    return salida


def validar_archivo(ruta: str) -> int:
    try:
        with open(ruta, encoding="utf-8") as fh:
            errores = validar_mensaje(fh.read())
    except OSError as exc:
        print(f"✗ no pude leer {ruta}: {exc}", file=sys.stderr)
        return 2
    if errores:
        for e in errores:
            print(f"BLOQUEADO: {e}", file=sys.stderr)
        return 1
    return 0


def validar_rango(rango: str) -> int:
    try:
        out = subprocess.run(
            ["git", "log", f"--format={FORMATO_LOG}", rango], capture_output=True, text=True, check=True
        ).stdout
    except subprocess.CalledProcessError as exc:
        print(f"✗ rango inválido ({rango}): {exc.stderr.strip()}", file=sys.stderr)
        return 2
    mala = 0
    for _hash, cuerpo in commits_a_validar(out):
        errores = validar_mensaje(cuerpo)
        if errores:
            mala += 1
            print(f"✗ {_hash[:8]}: {errores[0]}", file=sys.stderr)
    if mala:
        print(f"{mala} commit(s) inválidos en {rango}, sin contar los de merge", file=sys.stderr)
        return 1
    print(f"✓ commits del rango {rango} válidos")
    return 0


def self_test() -> int:
    # (mensaje, errores esperados como subcadena — vacío = debe pasar)
    casos = [
        ("feat(caja): conciliar pagos mercantil", []),
        ("fix: corregir cálculo igtf en notas mixtas", []),
        ("Feat: Mayúscula", ["formato inválido", "mayúscula"]),
        ("feature: tipo inexistente", ["formato inválido"]),
        ("feat(x): descripción.", ["punto"]),
        ("", ["vacío"]),
        ("feat(x): ok\n\nCo-Authored-By: Bot", ["autoría"]),
        ("feat(x): ok\n\n🤖 Generated with Claude Code", ["autoría"]),
        ("feat: clasifica con Claude las solicitudes entrantes", []),  # nombra la herramienta: no es autoría
    ]
    fallos = 0
    for msg, esperado in casos:
        errores = [e.lower() for e in validar_mensaje(msg)]
        if esperado:
            ok = errores and all(any(e in err for err in errores) for e in esperado)
        else:
            ok = not errores
        if not ok:
            fallos += 1
            print(f"✗ self-test falló para {msg!r}: errores={errores}", file=sys.stderr)
    # --rango: el commit inicial y los de un padre se validan; los de merge, no
    raw = ("1\x00\x00feat: inicial\n\x1e\n"
           "2\x001 0\x00Merge branch 'x' into 'develop'\n\x1e\n"
           "3\x001\x00feat: siguiente\n\x1e\n")
    if [h for h, _ in commits_a_validar(raw)] != ["1", "3"]:
        fallos += 1
        print("✗ self-test falló en --rango: los commits de merge deben quedar fuera", file=sys.stderr)
    if fallos:
        print(f"✗ {fallos} casos fallidos", file=sys.stderr)
        return 1
    print("✓ self-test OK")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    if args[0] == "--self-test":
        return self_test()
    if args[0] == "--rango":
        if len(args) < 2:
            print("uso: --rango BASE..HEAD", file=sys.stderr)
            return 2
        return validar_rango(args[1])
    return validar_archivo(args[0])


if __name__ == "__main__":
    sys.exit(main())
