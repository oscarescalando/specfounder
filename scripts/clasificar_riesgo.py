#!/usr/bin/env python3
"""clasificar_riesgo.py — nivel de riesgo de un diff para decidir la revisión, sin modelo.

Uso:
  clasificar_riesgo.py [RUTA_DIFF]   lee el diff de RUTA_DIFF o de stdin (salida de `git diff`)
  clasificar_riesgo.py --json [...]  mismo análisis, salida JSON
  clasificar_riesgo.py --self-test

Niveles: SIN_RIESGO (solo docs, tests o imágenes), MEDIO (cualquier otro archivo, o diff grande),
ALTO (ruta/contenido sensible — exige revisor-seguridad). El nivel es el máximo de las razones.
Ante la duda sube: lo que ninguna regla reconoce es MEDIO, nunca SIN_RIESGO.

Reglas en un conf neutro (una por línea, `#` comenta):
  patron_fnmatch | area | nivel          → casa con las rutas cambiadas, sin distinguir mayúsculas; sin `/`
                                           casa a cualquier profundidad y `**/x` también en la raíz
  codigo:<patron> | area | nivel         → igual, pero no mira docs, tests ni imágenes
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
# Lo único que puede quedar SIN_RIESGO. Un archivo oculto (.env, .npmrc) nunca entra aquí.
INERTE = re.compile(
    r"^docs/|\.(md|mdx|rst|adoc|png|jpe?g|gif|webp|ico|woff2?)$"
    r"|(^|/)(tests?|__tests__)/|(^|/)test_[^/]+\.py$|_(test|spec)\.[a-z]+$|\.(test|spec)\.[a-z]+$"
    r"|(^|/)[^/]*[a-z0-9]Tests?\.(php|java|kt|cs|swift|scala)$")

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


def ruta_de(texto: str) -> str:
    """Ruta de una cabecera del diff: sin comillas, escapes ni prefijo (`b/`, `w/`…). «» si es /dev/null."""
    texto = texto.rstrip("\t\r")
    if len(texto) > 1 and texto[0] == texto[-1] == '"':  # git escapa así las rutas con acentos
        crudo = re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m.group(1), 8) & 255]), texto[1:-1].encode("utf-8"))
        texto = crudo.decode("utf-8", "replace").replace('\\"', '"').replace("\\\\", "\\")
    return "" if texto == "/dev/null" else re.sub(r"^[abciow]/", "", texto)


def archivos_y_anadidas(diff: str) -> tuple[list[str], list[tuple[str, str]]]:
    """(rutas cambiadas, [(ruta, línea añadida sin el `+`)]). Cuenta también lo borrado, renombrado y binario."""
    rutas: list[str] = []
    anadidas: list[tuple[str, str]] = []
    actual, viejas, nuevas = "", 0, 0  # líneas que quedan del bloque @@: dentro, `+++` es contenido

    def anota(ruta: str) -> None:
        if ruta and ruta not in rutas:
            rutas.append(ruta)

    for ln in diff.split("\n"):  # no splitlines(): parte también por \f o U+2028 y descuadra el bloque
        if viejas > 0 or nuevas > 0:
            if ln.startswith("+"):
                anadidas.append((actual, ln[1:]))
                nuevas -= 1
            elif ln.startswith("-"):
                viejas -= 1
            elif not ln.startswith("\\"):
                viejas, nuevas = viejas - 1, nuevas - 1
            continue
        if m := re.match(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@", ln):
            viejas, nuevas = int(m.group(1) or 1), int(m.group(2) or 1)
        elif m := re.match(r"^(?:---|\+\+\+|rename from|rename to|copy to) (.+)$", ln):
            actual = ruta_de(m.group(1)) or actual
            anota(ruta_de(m.group(1)))
        elif m := re.match(r'^diff --git (?:"?[a-z]/.+?"?) ("?[a-z]/.+)$', ln):
            actual = ruta_de(m.group(1))
            anota(actual)  # binarios y cambios de permisos no traen `+++`
        elif ln.startswith("+"):
            anadidas.append((actual, ln[1:]))
    return rutas, anadidas


def es_inerte(ruta: str) -> bool:
    return not ruta.rsplit("/", 1)[-1].startswith(".") and bool(INERTE.search(ruta))


def casa(ruta: str, patron: str) -> bool:
    ruta, patron = ruta.lower(), patron.lower()
    candidatas = [ruta, "/" + ruta] + ([] if "/" in patron else [ruta.rsplit("/", 1)[-1]])
    return any(fnmatch.fnmatchcase(c, patron) for c in candidatas)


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

    def lista(xs: list[str]) -> str:
        return ", ".join(xs[:3]) + ("…" if len(xs) > 3 else "")

    con_efecto = [p for p in rutas if not es_inerte(p)]
    if not rutas:
        sube("MEDIO", "no reconozco ningún archivo en el diff: revísalo")
    elif not con_efecto:
        sube("SIN_RIESGO", "solo docs, tests o imágenes")
    else:
        sube("MEDIO", f"código o configuración: {lista(con_efecto)}")
    if len(anadidas) >= DIFF_GRANDE:
        sube("MEDIO", f"diff grande ({len(anadidas)} líneas añadidas ≥ {DIFF_GRANDE})")
    for patron, area, n in reglas:
        if patron.startswith("contenido:"):
            rx = re.compile(patron[len("contenido:"):])
            tocados = sorted({r for r, a in anadidas if rx.search(a)})
            if tocados:
                sube(n, f"contenido sensible ({area}) en {lista(tocados)}")
        else:
            solo_codigo = patron.startswith("codigo:")
            patron = patron.removeprefix("codigo:")
            tocados = [p for p in (con_efecto if solo_codigo else rutas) if casa(p, patron)]
            if tocados:
                sube(n, f"ruta de {area} ({patron}): {lista(tocados)}")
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
    assert r["nivel"] == "SIN_RIESGO" and any("solo docs" in x for x in r["razones"]), r

    r = clasificar("+++ b/.env\n+++ b/.env\n+" + "x\n" * 5, reglas)
    assert r["nivel"] == "ALTO" and any(".env*" in x for x in r["razones"]), r

    r = clasificar("+++ b/src/db.py\n+password = 'hunter2hunter2'\n", reglas)
    assert r["nivel"] == "ALTO" and any("credenciales" in x for x in r["razones"]), r

    r = clasificar("+++ b/migrations/0002_add.py\n+x = 1\n", reglas)
    assert r["nivel"] == "MEDIO" and any("migraciones" in x for x in r["razones"]), r

    grande = "+++ b/src/gen.py\n" + "+y\n" * DIFF_GRANDE
    assert clasificar(grande, reglas)["nivel"] == "MEDIO"

    p.unlink()

    # Con el conf que se instala: el código sin regla se revisa y lo sensible sube, esté donde esté.
    reglas = cargar_reglas(CONF_DEFAULT)
    esperado = {
        "SIN_RIESGO": ("README.md", "docs/auth.md", "tests/test_login.py", "app/tests/x.py", "src/cobro.test.ts",
                       "tests/Feature/PagoTest.php", "src/test/java/LoginTest.java", "web/logo.png"),
        "MEDIO": ("src/app.py", "main.rs", "web/App.tsx", "Dockerfile", "api/Dockerfile", "requirements.txt",
                  "migrations/001.sql", "db/migrations/001.sql", "web/package-lock.json", "src/authors.py",
                  "src/latest.py", "config/app.yml", ".gitignore"),
        "ALTO": (".env", "config/.env.prod", "tests/.env", "secrets/k.txt", "a/secrets/k.txt", "credentials.json",
                 "src/auth/login.py", "auth.go", "app/Http/Controllers/AuthController.php", "app/pagos/cobro.php",
                 "src/PaymentService.java", "app/Policies/OrdenPolicy.php", "src/authorization.rs"),
    }
    for nivel, rutas in esperado.items():
        for ruta in rutas:
            r = clasificar(f"--- a/{ruta}\n+++ b/{ruta}\n@@ -1 +1 @@\n-x\n+y\n", reglas)
            assert r["nivel"] == nivel, (ruta, r)

    # Cambios sin `+++ b/…`: borrar, renombrar, binario, rutas con acentos, diff sin prefijos o ilegible.
    borrado = "diff --git a/src/auth.py b/src/auth.py\n--- a/src/auth.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-x\n"
    renombrado = "diff --git a/src/auth.py b/src/x.py\nsimilarity index 100%\nrename from src/auth.py\nrename to src/x.py\n"
    assert clasificar(borrado, reglas)["nivel"] == clasificar(renombrado, reglas)["nivel"] == "ALTO"
    r = clasificar("diff --git a/lib/x.so b/lib/x.so\nBinary files a/lib/x.so and b/lib/x.so differ\n", reglas)
    assert r["nivel"] == "MEDIO" and r["archivos"] == ["lib/x.so"], r
    r = clasificar('+++ "b/src/pagos/a\\303\\261o.py"\n@@ -0,0 +1 @@\n+x\n', reglas)
    assert r["nivel"] == "ALTO" and r["archivos"] == ["src/pagos/año.py"], r
    assert clasificar("+++ src/app.py\n@@ -0,0 +1 @@\n+x\n", reglas)["archivos"] == ["src/app.py"]
    assert clasificar("esto no es un diff\n", reglas)["nivel"] == "MEDIO"
    r = clasificar("+++ b/src/a.py\n@@ -0,0 +1,2 @@\n+x\fy\n+z\n+++ b/src/auth.py\n@@ -0,0 +1 @@\n+x\n", reglas)
    assert r["archivos"] == ["src/a.py", "src/auth.py"], r
    # Dentro de un bloque @@, `+++` es contenido; y el aviso nombra solo el archivo que lo contiene.
    r = clasificar("+++ b/README.md\n@@ -0,0 +1 @@\n+++ b/src/auth.py\n+++ b/docs/b.md\n@@ -0,0 +1 @@\n"
                   "+password = 'hunter2hunter2'\n", reglas)
    assert r["archivos"] == ["README.md", "docs/b.md"] and "en docs/b.md" in " ".join(r["razones"]), r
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
