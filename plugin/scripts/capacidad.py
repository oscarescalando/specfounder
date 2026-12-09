#!/usr/bin/env python3
"""capacidad.py — inventario de capacidad de verificación del proyecto destino (0 tokens).

Responde, sin modelo, la pregunta que `sf-implementar` y `sf-revisar` necesitan antes de
delegar: ¿cómo se verifica algo AQUÍ? Detecta git, runners de test, typecheck, linters,
formatters y CI por sus archivos de manifiesto — nunca ejecuta los tests, solo los declara.

Uso:
  capacidad.py inventario [RUTA]    lo que hay y el comando de verificación de cada cosa
  capacidad.py verificar [RUTA]     SOLO el comando único sugerido para "todo verde" (o nada)
  capacidad.py guardar [RUTA]       escribe el inventario en .specfounder/CAPACIDAD.md
  capacidad.py --json [RUTA]
  capacidad.py --self-test

Exit 0 bien · 2 uso incorrecto. (No tener tests no es error: es un hallazgo que se reporta.)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# (etiqueta, archivo-de-manifiesto, comando de verificación, tipo)
DETECTORES = (
    ("git", ".git", None, "base"),
    ("tests-python", "pytest.ini", "python3 -m pytest -x -q", "test"),
    ("tests-python", "conftest.py", "python3 -m pytest -x -q", "test"),
    ("tests-python", "pyproject.toml", "python3 -m pytest -x -q", "test"),
    ("tests-node", "package.json", "npm test -- --run 2>/dev/null || npx vitest run", "test"),
    ("tests-go", "go.mod", "go test ./...", "test"),
    ("tests-rust", "Cargo.toml", "cargo test", "test"),
    ("tests-php", "phpunit.xml", "vendor/bin/phpunit", "test"),
    ("tests-php", "composer.json", "composer test 2>/dev/null || vendor/bin/phpunit", "test"),
    ("tests-java-maven", "pom.xml", "mvn -q test", "test"),
    ("tests-java-gradle", "build.gradle", "gradle test", "test"),
    ("tests-ruby", "Gemfile", "bundle exec rake test", "test"),
    ("typecheck-python", "mypy.ini", "python3 -m mypy .", "typecheck"),
    ("typecheck-node", "tsconfig.json", "npx tsc --noEmit", "typecheck"),
    ("lint-python", ".ruff.toml", "python3 -m ruff check .", "lint"),
    ("lint-python", "ruff.toml", "python3 -m ruff check .", "lint"),
    ("lint-node", ".eslintrc.json", "npx eslint .", "lint"),
    ("lint-node", "eslint.config.js", "npx eslint .", "lint"),
    ("lint-go", ".golangci.yml", "golangci-lint run", "lint"),
    ("lint-php", "phpcs.xml", "vendor/bin/phpcs", "lint"),
    ("format-python", ".pre-commit-config.yaml", "pre-commit run --all-files", "format"),
    ("ci-github", ".github/workflows", None, "ci"),
    ("ci-gitlab", ".gitlab-ci.yml", None, "ci"),
)


def inventario(ruta: Path) -> list[dict]:
    hallados: list[dict] = []
    vistos: set[str] = set()
    for etiqueta, manifiesto, comando, tipo in DETECTORES:
        if etiqueta in vistos:
            continue
        f = ruta / manifiesto
        if f.is_file() or (f.is_dir() and any(f.iterdir()) if f.is_dir() else False):
            vistos.add(etiqueta)
            hallados.append({"capacidad": etiqueta, "tipo": tipo, "evidencia": manifiesto, "comando": comando})
    return hallados


def comando_unico(hallados: list[dict]) -> str:
    cmds = [h["comando"] for h in hallados if h["comando"]]
    return " && ".join(cmds) if cmds else ""


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        assert inventario(p) == [], "directorio vacío → sin capacidad (no es error)"
        (p / "go.mod").write_text("module x\n", encoding="utf-8")
        (p / "eslint.config.js").write_text("export default {}\n", encoding="utf-8")
        h = inventario(p)
        caps = {x["capacidad"] for x in h}
        assert caps == {"tests-go", "lint-node"}, caps
        u = comando_unico(h)
        assert "go test" in u and "eslint" in u
        (p / ".github" / "workflows").mkdir(parents=True)
        (p / ".github" / "workflows" / "ci.yml").write_text("on: push\n", encoding="utf-8")
        assert any(x["capacidad"] == "ci-github" for x in inventario(p))
        # .github/workflows vacío NO cuenta (directorio que existe pero sin contenido)
        with tempfile.TemporaryDirectory() as d2:
            q = Path(d2)
            (q / ".github" / "workflows").mkdir(parents=True)
            assert not any(x["capacidad"] == "ci-github" for x in inventario(q))
    print("✓ self-test OK")
    return 0


def _proyecto(args: list[str]) -> Path:
    candidata = next((a for a in args if not a.startswith("-")), ".")
    p = Path(candidata).expanduser().resolve()
    if not p.is_dir():
        print(f"✗ {p} no es un directorio", file=sys.stderr)
        sys.exit(2)
    return p


def _tabla(hallados: list[dict]) -> str:
    if not hallados:
        return "Sin capacidad de verificación declarada (sin git, sin tests, sin CI)."
    lineas = ["| Capacidad | Tipo | Evidencia | Comando |", "|---|---|---|---|"]
    for h in hallados:
        lineas.append(f"| {h['capacidad']} | {h['tipo']} | `{h['evidencia']}` | `{h['comando'] or '—'}` |")
    return "\n".join(lineas)


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args:
        print(__doc__)
        return 2
    cmd = args[0]
    json_out = "--json" in args
    ruta = _proyecto([a for a in args[1:] if a != "--json"])
    hallados = inventario(ruta)
    if cmd == "inventario":
        if json_out:
            print(json.dumps({"proyecto": str(ruta), "capacidades": hallados,
                              "verificacion_unica": comando_unico(hallados)}, ensure_ascii=False, indent=2))
        else:
            print(_tabla(hallados))
            u = comando_unico(hallados)
            if u:
                print(f"\nVerificación única sugerida: `{u}`")
        return 0
    if cmd == "verificar":
        u = comando_unico(hallados)
        if u:
            print(u)
            return 0
        print("# sin comando de verificación declarado — verifica por lectura o añade tests", file=sys.stderr)
        return 1
    if cmd == "guardar":
        destino = ruta / ".specfounder" / "CAPACIDAD.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        u = comando_unico(hallados)
        destino.write_text(
            "# CAPACIDAD — cómo se verifica este proyecto\n\n"
            "<!-- generado por capacidad.py; regenerar tras cambios de stack -->\n\n"
            + _tabla(hallados)
            + (f"\n\nVerificación única: `{u}`\n" if u else "\n\nSin comando de verificación declarado.\n"),
            encoding="utf-8")
        print(f"✓ {destino}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
