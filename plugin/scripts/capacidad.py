#!/usr/bin/env python3
"""capacidad.py — inventario de capacidad de verificación del proyecto destino (0 tokens).

Responde, sin modelo, la pregunta que `sf-implementar` y `sf-revisar` necesitan antes de
delegar: ¿cómo se verifica algo AQUÍ? Detecta git, runners de test, typecheck, linters,
formatters y CI por sus archivos de manifiesto — nunca ejecuta los tests, solo los declara.
Si el proyecto declara su propio script de tests, ese es el comando.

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
import re
import sys
from pathlib import Path


def _leer(manifiesto: Path) -> dict:
    try:
        datos = json.loads(manifiesto.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def _script_test(datos: dict) -> str:
    guion = str((datos.get("scripts") or {}).get("test") or "")
    return "" if "no test specified" in guion else guion  # el que escribe `npm init`: no prueba nada


def _dependencias(datos: dict) -> set[str]:
    return {p for s in ("dependencies", "devDependencies", "require", "require-dev") for p in (datos.get(s) or {})}


def tests_node(manifiesto: Path) -> str | None:
    datos = _leer(manifiesto)
    guion, usa = _script_test(datos), _dependencias(datos)
    if guion:
        # En una terminal, vitest se queda vigilando los archivos si no se le pide una sola pasada.
        vigila = re.search(r"(?:^|[\s&|;])vitest(?=\s|$)(?!.*(?:\brun\b|-watch))[^&|;]*$", guion)
        return "npm test -- --run" if vigila else "npm test"
    return "npx vitest run" if "vitest" in usa else "npx jest" if "jest" in usa else None


def tests_php(manifiesto: Path) -> str | None:
    datos = _leer(manifiesto)
    usa = _dependencias(datos)
    if _script_test(datos):
        return "composer test"
    return "vendor/bin/pest" if "pestphp/pest" in usa else "vendor/bin/phpunit" if "phpunit/phpunit" in usa else None


def typecheck_node(manifiesto: Path) -> str:
    # Un tsconfig que solo reparte el trabajo entre otros (el de la plantilla de Vite) no comprueba nada
    # con --noEmit: siempre da verde. Se busca en el texto porque admite comentarios y no es JSON estricto.
    texto = manifiesto.read_text(encoding="utf-8", errors="replace")
    reparte = re.search(r'"references"\s*:\s*\[\s*\{', texto) and re.search(r'"(?:files|include)"\s*:\s*\[\s*\]', texto)
    vue = "vue-tsc" in _dependencias(_leer(manifiesto.with_name("package.json")))  # tsc no entiende los .vue
    return f"npx {'vue-tsc' if vue else 'tsc'} {'-b' if reparte else '--noEmit'}"


# (etiqueta, archivo-de-manifiesto, comando de verificación, tipo)
# Si el comando depende de lo que diga el manifiesto, es una función que lo lee; None = no hay nada que ejecutar.
# Ningún comando lleva «||» ni esconde errores: la verificación única solo puede dar verde si todo pasa.
DETECTORES = (
    ("git", ".git", None, "base"),
    ("tests-python", "pytest.ini", "python3 -m pytest -x -q", "test"),
    ("tests-python", "conftest.py", "python3 -m pytest -x -q", "test"),
    ("tests-python", "pyproject.toml", "python3 -m pytest -x -q", "test"),
    ("tests-node", "package.json", tests_node, "test"),
    ("tests-go", "go.mod", "go test ./...", "test"),
    ("tests-rust", "Cargo.toml", "cargo test --workspace", "test"),  # sin él, solo prueba el paquete de la raíz
    ("tests-php", "composer.json", tests_php, "test"),
    ("tests-php", "phpunit.xml", "vendor/bin/phpunit", "test"),
    ("tests-java-maven", "pom.xml", "mvn -q test", "test"),
    ("tests-java-gradle", "build.gradle", "gradle test", "test"),
    ("tests-ruby", "Gemfile", "bundle exec rake test", "test"),
    ("typecheck-python", "mypy.ini", "python3 -m mypy .", "typecheck"),
    ("typecheck-node", "tsconfig.json", typecheck_node, "typecheck"),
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
            if callable(comando):
                comando = comando(f)
                if comando is None:
                    continue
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
    for manifiesto, contenido, esperado in (
        ("package.json", {"scripts": {"test": "jest"}, "devDependencies": {"vitest": "3"}}, "npm test"),
        ("package.json", {"scripts": {"test": "eslint . && vitest --coverage"}}, "npm test -- --run"),
        ("package.json", {"scripts": {"test": "vitest run --coverage"}}, "npm test"),
        ("package.json", {"scripts": {"test": "vitest && eslint ."}}, "npm test"),
        ("package.json", {"scripts": {"test:unit": "vitest"}, "devDependencies": {"vitest": "3"}}, "npx vitest run"),
        ("package.json", {"scripts": {"test": 'echo "Error: no test specified" && exit 1'}}, ""),
        ("composer.json", {"scripts": {"test": ["@php artisan test"]}, "require-dev": {"phpunit/phpunit": "12"}}, "composer test"),
        ("composer.json", {"require-dev": {"pestphp/pest": "4", "phpunit/phpunit": "12"}}, "vendor/bin/pest"),
        ("composer.json", {"require": {"php": "8.4"}}, ""),
        ("tsconfig.json", {"include": ["src"], "references": [{"path": "./tsconfig.node.json"}]}, "npx tsc --noEmit"),
        ("tsconfig.json", {"files": [], "references": [{"path": "./tsconfig.app.json"}]}, "npx tsc -b"),
    ):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / manifiesto).write_text(json.dumps(contenido), encoding="utf-8")
            assert comando_unico(inventario(Path(d))) == esperado, (manifiesto, contenido, inventario(Path(d)))
    _probar_en_rojo()
    print("✓ self-test OK")
    return 0


def _probar_en_rojo() -> None:
    """Ejecuta la verificación única de un proyecto que lo tiene todo, con herramientas simuladas:
    en cuanto falla una cualquiera, el resultado debe ser rojo."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        for _, manifiesto, comando, _ in DETECTORES:
            if comando:
                (p / manifiesto).write_text('{"scripts": {"test": "vitest"}}', encoding="utf-8")
        comandos = [h["comando"] for h in inventario(p)]
        (p / "vendor" / "bin").mkdir(parents=True)
        for programa in {c.split()[0] for c in comandos}:
            simulado = p / programa
            simulado.write_text('#!/bin/sh\n[ "$0 $*" != "$EN_ROJO" ]\n', encoding="utf-8")
            simulado.chmod(0o755)

        def verificar(en_rojo: str) -> int:
            programa, _, resto = en_rojo.partition(" ")
            ruta = programa if "/" in programa else f"{p}/{programa}"
            return subprocess.run(comando_unico(inventario(p)), shell=True, cwd=p,
                                  env={"PATH": str(p), "EN_ROJO": f"{ruta} {resto}"}).returncode

        assert len(comandos) == len({e for e, _, c, _ in DETECTORES if c}), comandos
        assert verificar("") == 0, "todo en verde → verde"
        for c in comandos:
            assert verificar(c) != 0, f"falla «{c}» y la verificación única da verde"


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
