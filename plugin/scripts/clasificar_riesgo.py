#!/usr/bin/env python3
"""clasificar_riesgo.py — nivel de riesgo de un diff para decidir la revisión, sin modelo.

Uso:
  clasificar_riesgo.py [RUTA_DIFF]   lee el diff de RUTA_DIFF o de stdin (salida de `git diff`)
  clasificar_riesgo.py --json [...]  mismo análisis, salida JSON
  clasificar_riesgo.py --self-test

Niveles: SIN_RIESGO (docs/tests), MEDIO (diff grande o ruta de riesgo medio),
ALTO (ruta/contenido sensible — exige revisor-seguridad). El nivel es el máximo de las razones.

Reglas en un conf neutro (una por línea, `#` comenta):
  patron_fnmatch | area | nivel          → casa con las rutas cambiadas
  contenido:<regex> | area | nivel       → casa con las líneas añadidas (+)

Exit 0 bien · 2 uso incorrecto. (El nivel del diff no cambia el exit: lo decide quien invoca.)
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

CONF_DEFAULT = Path(__file__).resolve().parent / "rutas-sensibles.conf"
DIFF_GRANDE = 800  # líneas añadidas a partir de las cuales el diff ya no se revisa "de un vistazo"
SOLO_DOCS = re.compile(r"^(docs/|.*\.md$|tests?/|.*_test\.[a-z]+$|test_[a-z_]+\.py$)")

FILA = re.compile(r"^(contenido:.+?|[^#\s][^|]*)\s*\|\s*([^|]+?)\s*\|\s*(ALTO|MEDIO)\s*$")


def cargar_reglas(conf: Path) -> list[tuple[str, str, str]]:
    reglas = []
    for n, ln in enumerate(conf.read_text(encoding="utf-8").splitlines(), 1):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        m = FILA.match(ln)
        if not m:
            raise ValueError(f"{conf}:{n}: fila no válida (formato `patron | area | nivel`): {ln}")
        reglas.append((m.group(1).strip(), m.group(2).strip(), m.group(3)))
    return reglas


def archivos_y_anadidas(diff: str) -> tuple[list[str], list[str]]:
    """(rutas cambiadas, líneas añadidas sin el `+`)"""
    rutas, anadidas = [], []
    for ln in diff.splitlines():
        m = re.match(r"^\+\+\+\s+b/(.+)$", ln)
        if m and m.group(1) != "/dev/null":
            if m.group(1) not in rutas:
                rutas.append(m.group(1))
            continue
        if ln.startswith("+") and not ln.startswith("+++"):
            anadidas.append(ln[1:])
    return rutas, anadidas


def clasificar(diff: str, reglas: list[tuple[str, str, str]]) -> dict:
    rutas, anadidas = archivos_y_anadidas(diff)
    razones: list[str] = []
    nivel = "SIN_RIESGO"
    orden = {"SIN_RIESGO": 0, "MEDIO": 1, "ALTO": 2}

    def sube(n: str, r: str) -> None:
        nonlocal nivel
        if orden[n] > orden[nivel]:
            nivel = n
        if r not in razones:
            razones.append(r)

    if rutas and all(SOLO_DOCS.match(p) for p in rutas):
        sube("SIN_RIESGO", "solo docs/tests/markdown")
    if len(anadidas) >= DIFF_GRANDE:
        sube("MEDIO", f"diff grande ({len(anadidas)} líneas añadidas ≥ {DIFF_GRANDE})")
    for patron, area, n in reglas:
        if patron.startswith("contenido:"):
            rx = re.compile(patron[len("contenido:"):])
            tocados = sorted({r for r in rutas if any(rx.search(a) for a in anadidas)})
            if tocados:
                sube(n, f"contenido sensible ({area}) en {', '.join(tocados[:3])}{'…' if len(tocados) > 3 else ''}")
        else:
            tocados = [p for p in rutas if fnmatch.fnmatch(p, patron)]
            if tocados:
                sube(n, f"ruta de {area} ({patron}): {', '.join(tocados[:3])}{'…' if len(tocados) > 3 else ''}")
    return {"nivel": nivel, "razones": razones, "archivos": rutas, "lineas_anadidas": len(anadidas)}


def self_test() -> int:
    import tempfile
    conf = """# conf neutra de ejemplo
contenido:(password|secret|api_key)\\s*[:=] | credenciales | ALTO
.env* | entorno | ALTO
migrations/* | migraciones | MEDIO
"""
    with tempfile.NamedTemporaryFile("w", suffix=".conf", delete=False) as f:
        f.write(conf)
        p = Path(f.name)
    reglas = cargar_reglas(p)
    assert len(reglas) == 3

    r = clasificar("diff --git a/docs/guia.md b/docs/guia.md\n+++ b/docs/guia.md\n+a\n+b\n", reglas)
    assert r["nivel"] == "SIN_RIESGO" and any("docs/tests" in x for x in r["razones"]), r

    r = clasificar("+++ b/.env\n+++ b/.env\n+" + "x\n" * 5, reglas)
    assert r["nivel"] == "ALTO" and any(".env*" in x for x in r["razones"]), r

    r = clasificar("+++ b/src/db.py\n+password = 'hunter2hunter2'\n", reglas)
    assert r["nivel"] == "ALTO" and any("credenciales" in x for x in r["razones"]), r

    r = clasificar("+++ b/migrations/0002_add.py\n+x = 1\n", reglas)
    assert r["nivel"] == "MEDIO" and any("migraciones" in x for x in r["razones"]), r

    grande = "+++ b/src/gen.py\n" + "+y\n" * DIFF_GRANDE
    assert clasificar(grande, reglas)["nivel"] == "MEDIO"

    r = clasificar("+++ b/src/app.py\n+print('hola')\n", reglas)
    assert r["nivel"] == "SIN_RIESGO", r
    p.unlink()
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    json_out = "--json" in args
    args = [a for a in args if a != "--json"]
    if "--self-test" in args:
        return self_test()
    if len(args) > 1:
        print(__doc__)
        return 2
    if args:
        diff = Path(args[0]).read_text(encoding="utf-8")
    else:
        diff = sys.stdin.read()
        if not diff.strip():
            print(__doc__)
            return 2
    reglas = cargar_reglas(CONF_DEFAULT)
    r = clasificar(diff, reglas)
    if json_out:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"NIVEL: {r['nivel']}")
        for x in r["razones"]:
            print(f"  - {x}")
        print(f"  ({len(r['archivos'])} archivos, {r['lineas_anadidas']} líneas añadidas)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
