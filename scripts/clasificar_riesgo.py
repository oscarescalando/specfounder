#!/usr/bin/env python3
"""clasificar_riesgo.py — nivel de riesgo de un diff para decidir la revisión, sin modelo.

Uso:
  clasificar_riesgo.py [RUTA_DIFF]   lee el diff de RUTA_DIFF o de stdin (salida de `git diff`)
  clasificar_riesgo.py --json [...]  mismo análisis, salida JSON
  clasificar_riesgo.py --conservar CONF PROYECTO   pasa a .specfounder/ las reglas tuyas que haya en CONF, la
                                     copia instalada (lo hacen los instaladores antes de renovarla)
  clasificar_riesgo.py --self-test

Niveles: SIN_RIESGO (solo docs, tests o imágenes), MEDIO (cualquier otro archivo, o diff grande),
ALTO (ruta/contenido sensible — exige revisor-seguridad). El nivel es el máximo de las razones.
Ante la duda sube: lo que ninguna regla reconoce es MEDIO, nunca SIN_RIESGO.

Reglas en un conf neutro (una por línea, `#` comenta):
  patron_fnmatch | area | nivel          → casa con las rutas cambiadas, sin distinguir mayúsculas; sin `/`
                                           casa a cualquier profundidad y `**/x` también en la raíz
  codigo:<patron> | area | nivel         → igual, pero no mira docs, tests ni imágenes
  palabra:<a, b c> | area | nivel        → palabras enteras de la ruta (`userRoles.ts` → user, roles), en los
                                           mismos archivos que `codigo:`
  contenido:<regex> | area | nivel       → casa con las líneas añadidas (+)

Las del kit están junto a este script y se renuevan al reinstalar. Las de cada proyecto van en
.specfounder/rutas-sensibles.conf: se suman a las del kit, y la que nombra lo mismo que otra del kit la
sustituye (así se baja a MEDIO una que allí no es sensible).

Exit 0 bien · 2 uso incorrecto o reglas no válidas. (El nivel del diff no cambia el exit: lo decide quien invoca.)
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
import unicodedata
from pathlib import Path

CONF = "rutas-sensibles.conf"
CONF_DEFAULT = Path(__file__).resolve().parent / CONF
RETIRADA = "#~"  # en el conf del kit, regla de una versión anterior: en una copia instalada no es del usuario
CABECERA_PROPIA = """# Reglas de riesgo de este proyecto. Se suman a las del kit, y reinstalar no toca este archivo.
# Formato: `patron | area | nivel`, el mismo que explica el rutas-sensibles.conf del kit.
# La que nombra lo mismo que otra del kit la sustituye: así se baja a MEDIO.
"""
DIFF_GRANDE = 800  # líneas añadidas a partir de las cuales el diff ya no se revisa "de un vistazo"
# Lo único que puede quedar SIN_RIESGO. Un archivo oculto (.env, .npmrc) nunca entra aquí.
INERTE = re.compile(
    r"^docs/|\.(md|mdx|rst|adoc|png|jpe?g|gif|webp|ico|woff2?)$"
    r"|(^|/)(tests?|__tests__)/|(^|/)test_[^/]+\.py$|_(test|spec)\.[a-z]+$|\.(test|spec)\.[a-z]+$"
    r"|(^|/)[^/]*[a-z0-9]Tests?\.(php|java|kt|cs|swift|scala)$")

FILA = re.compile(r"^(contenido:.+?|[^#\s][^|]*)\s*\|\s*([^|]+?)\s*\|\s*(ALTO|MEDIO)\s*$")
Regla = tuple[str, str, str]  # patrón, área y nivel


def palabras(texto: str) -> str:
    """Palabras de una ruta, sin acentos y separando camelCase: `src/userRoles.ts` → « src user roles ts »."""
    plano = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    plano = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z0-9])(?=[A-Z][a-z])", " ", plano)
    return f" {' '.join(re.findall('[a-z0-9]+', plano.lower()))} "


def reglas_de(fila: str) -> list[Regla]:
    """Las reglas de una fila del conf: una, o una por palabra si es `palabra:a, b`."""
    m = FILA.match(fila)
    if not m:
        raise ValueError("fila no válida (formato `patron | area | nivel`, con nivel ALTO o MEDIO)")
    patron, area, nivel = m.group(1).strip(), m.group(2).strip(), m.group(3)
    if patron.startswith("contenido:"):
        try:
            re.compile(patron.removeprefix("contenido:"))
        except re.error as e:
            raise ValueError(f"expresión regular no válida ({e})") from None
    if not patron.startswith("palabra:"):
        return [(patron, area, nivel)]
    sueltas = [palabras(p).strip() for p in patron.removeprefix("palabra:").split(",") if p.strip()]
    if not sueltas or not all(sueltas):
        raise ValueError("falta una palabra con letras o números (formato `palabra:una, otra | area | nivel`)")
    return [(f"palabra:{p}", area, nivel) for p in sueltas]


def cargar_reglas(conf: Path) -> list[Regla]:
    reglas: list[Regla] = []
    for n, ln in enumerate(conf.read_text(encoding="utf-8-sig").splitlines(), 1):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        try:
            reglas += reglas_de(ln)
        except ValueError as e:
            raise ValueError(f"{conf}:{n}: {e}: {ln}") from None
    return reglas


def conf_propio(desde: Path) -> Path | None:
    """El conf del proyecto: el de la carpeta .specfounder/ más cercana hacia arriba, si lo tiene."""
    memoria = next((d / ".specfounder" for d in (desde, *desde.parents) if (d / ".specfounder").is_dir()), None)
    return memoria / CONF if memoria and (memoria / CONF).is_file() else None


def clave(patron: str) -> str:
    """Dos patrones con la misma clave miran lo mismo. Solo en los de contenido cuentan las mayúsculas."""
    return patron if patron.startswith("contenido:") else patron.removeprefix("codigo:").lower()


def juntar(kit: list[Regla], propias: list[Regla]) -> list[Regla]:
    """Las del proyecto se suman a las del kit, salvo la que mira lo mismo que otra: esa la sustituye."""
    suyas = {clave(p) for p, _, _ in propias}
    return [r for r in kit if clave(r[0]) not in suyas] + propias


def conservar(instalado: Path, proyecto: Path, kit: Path = CONF_DEFAULT) -> int:
    """Pasa a .specfounder/ las filas que el usuario añadió o cambió en la copia instalada del conf del kit.

    Devuelve cuántas. Una fila mal escrita no la detiene: la deja comentada, que perderla sería peor."""
    destino = proyecto / ".specfounder" / CONF
    previo = destino.read_text(encoding="utf-8-sig") if destino.is_file() else ""
    del_kit = [ln.strip() for ln in kit.read_text(encoding="utf-8").splitlines()]
    conocidas: set[Regla] = set()
    for ln in (*(x.removeprefix(RETIRADA).strip() for x in del_kit), *previo.splitlines()):
        try:
            conocidas.update(reglas_de(ln.strip()))
        except ValueError:
            pass  # comentario, línea en blanco o fila que ya estaba mal

    nuevas: list[str] = []
    cuantas, comentario = 0, []  # `comentario`: lo que el usuario escribió justo encima de su regla
    for ln in instalado.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            comentario = [*comentario, ln] if ln and ln not in del_kit else []
            continue
        try:
            reglas = reglas_de(ln)
            suyas = [r for r in reglas if r not in conocidas]
            if suyas and len(suyas) < len(reglas):  # añadió palabras a una fila del kit
                ln = f"palabra:{', '.join(p.removeprefix('palabra:') for p, _, _ in suyas)} | {suyas[0][1]} | {suyas[0][2]}"
        except ValueError:
            ln = f"# no válida: {ln}"
            suyas = [] if ln in previo else [ln]
        if suyas:
            nuevas += [*comentario, ln]
            cuantas += 1
        comentario = []
    if nuevas:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("\n".join([(previo or CABECERA_PROPIA).rstrip("\n"), "", *nuevas, ""]), encoding="utf-8")
    return cuantas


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


def clasificar(diff: str, reglas: list[Regla]) -> dict:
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
    sueltas = {p: palabras(p) for p in con_efecto}
    por_palabra: dict[tuple[str, str], tuple[list[str], list[str]]] = {}  # una razón por área, no por palabra
    for patron, area, n in reglas:
        if patron.startswith("contenido:"):
            rx = re.compile(patron.removeprefix("contenido:"))
            tocados = sorted({r for r, a in anadidas if rx.search(a)})
            if tocados:
                sube(n, f"contenido sensible ({area}) en {lista(tocados)}")
        elif patron.startswith("palabra:"):
            palabra = patron.removeprefix("palabra:")
            tocados = [p for p in con_efecto if f" {palabra} " in sueltas[p]]
            if tocados:
                halladas, donde = por_palabra.setdefault((area, n), ([], []))
                halladas.append(palabra)
                donde += [p for p in tocados if p not in donde]
        else:
            solo_codigo = patron.startswith("codigo:")
            patron = patron.removeprefix("codigo:")
            tocados = [p for p in (con_efecto if solo_codigo else rutas) if casa(p, patron)]
            if tocados:
                sube(n, f"ruta de {area} ({patron}): {lista(tocados)}")
    for (area, n), (halladas, donde) in por_palabra.items():
        sube(n, f"ruta de {area} ({', '.join(halladas)}): {lista(donde)}")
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
                       "tests/Feature/PagoTest.php", "src/test/java/LoginTest.java", "web/logo.png",
                       "docs/roles.md", "tests/test_jwt.py"),
        "MEDIO": ("src/app.py", "main.rs", "web/App.tsx", "Dockerfile", "api/Dockerfile", "requirements.txt",
                  "migrations/001.sql", "db/migrations/001.sql", "web/package-lock.json", "src/authors.py",
                  "src/latest.py", "config/app.yml", ".gitignore",
                  # llevan dentro «rol», «token», «charge» o «session», pero no son esa palabra
                  "src/control.ts", "src/useScroll.ts", "app/Controles.php", "src/tokenizer.py", "web/tokens.css",
                  "src/recharge.ts", "src/obsession.go"),
        "ALTO": (".env", "config/.env.prod", "tests/.env", "secrets/k.txt", "a/secrets/k.txt", "credentials.json",
                 "src/auth/login.py", "auth.go", "app/Http/Controllers/AuthController.php", "app/pagos/cobro.php",
                 "src/PaymentService.java", "app/Policies/OrdenPolicy.php", "src/authorization.rs",
                 "src/jwt.ts", "billing/charge.ts", "src/roles.ts", "app/Models/UserRole.php", "src/JWTManager.java",
                 "src/SesiónActiva.php", "app/sign-in/page.tsx", "app/TwoFactorController.php", "src/api/2fa.go",
                 "app/ReembolsoController.php", "src/facturación.ts", ".specfounder/rutas-sensibles.conf"),
    }
    for nivel, rutas in esperado.items():
        for ruta in rutas:
            r = clasificar(f"--- a/{ruta}\n+++ b/{ruta}\n@@ -1 +1 @@\n-x\n+y\n", reglas)
            assert r["nivel"] == nivel, (ruta, r)

    # Credenciales en la línea, con el nombre y el valor escritos de cualquier forma. Lo que solo las nombra no sube.
    lineas = {
        "ALTO": ("const PASSWORD = 'Verano2026ok';", "DB_PASSWORD = \"Verano2026ok\"", 'let apiKey: string = "a8f3k2x9q1";',
                 'token: str | None = "a8f3k2x9q1"', "contraseña := `la-de-siempre`", '  "db_password": "Verano2026",',
                 "    'token' => 'a8f3k2x9q1',", "$cfg['password'] = 'Verano2026';", "password: Verano2026ok  # provisional",
                 "SECRET_KEY: ${SECRET_KEY:-base64:Zx81kLm2}", "password = 'la de siempre'"),
        "MEDIO": ("    'password' => 'required|string|min:8|confirmed',", '  "password": "Contraseña",', "password: string;",
                  "newPassword: 'Escribe la contraseña nueva'", "const token = tokens[0]", "token = leer_token(2)",
                  "password = os.environ['DB_PASSWORD_2']", '<input type="password" name="clave1">',
                  "token: https://api.ejemplo.com/oauth2/token", "secret: ./secretos/clave1.txt"),
    }
    for nivel, textos in lineas.items():
        for texto in textos:
            r = clasificar(f"+++ b/src/db.txt\n@@ -0,0 +1 @@\n+{texto}\n", reglas)
            assert r["nivel"] == nivel, (texto, r)
    r = clasificar("+++ b/billing/charge.ts\n@@ -0,0 +1 @@\n+x\n", reglas)
    assert "ruta de pagos (billing, charge): billing/charge.ts" in r["razones"], r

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
    probar_reglas_propias()
    print("✓ self-test OK")
    return 0


def probar_reglas_propias() -> None:
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        proyecto = Path(d).resolve()
        (proyecto / ".specfounder").mkdir()
        (proyecto / "src").mkdir()
        propio = proyecto / ".specfounder" / CONF

        def nivel(ruta: str) -> tuple[int, str]:
            """(exit, salida) de clasificar un cambio en `ruta` desde una subcarpeta del proyecto."""
            p = subprocess.run([sys.executable, __file__], input=f"+++ b/{ruta}\n@@ -0,0 +1 @@\n+x\n".encode("utf-8"),
                               cwd=proyecto / "src", capture_output=True)
            return p.returncode, (p.stdout + p.stderr).decode("utf-8")

        # Se suman a las del kit, y la que nombra lo mismo la sustituye: baja esa y ninguna otra.
        assert "MEDIO" in nivel("src/tarifas.ts")[1] and "ALTO" in nivel("src/sessions.ts")[1]
        propio.write_text("palabra:tarifas | precios | ALTO\npalabra:sessions | terapia | MEDIO\n*LOGIN* | acceso | MEDIO\n",
                          encoding="utf-8")
        for ruta, esperado in {"src/tarifas.ts": "ALTO", "src/sessions.ts": "MEDIO", "src/login.ts": "MEDIO",
                               "src/session.ts": "ALTO", "src/jwt.ts": "ALTO"}.items():
            codigo, salida = nivel(ruta)
            assert codigo == 0 and f"NIVEL: {esperado}" in salida and "y 3 de " in salida, (ruta, salida)
        # Una regla mal escrita se dice con su línea: ni se ignora ni sale una traza.
        for mala in ("*x* | algo", "*x* | algo | BAJO", "contenido:(a | algo | ALTO", "palabra: , | algo | ALTO"):
            propio.write_text(f"# mis reglas\n{mala}\n", encoding="utf-8")
            codigo, salida = nivel("src/a.ts")
            assert codigo == 2 and f"{CONF}:2: " in salida and "Traceback" not in salida, (mala, salida)

        # Al reinstalar: del conf instalado se conserva lo del usuario, y solo eso.
        propio.unlink()
        kit = CONF_DEFAULT.read_text(encoding="utf-8")
        instalado = proyecto / "instalado.conf"
        instalado.write_text(kit.replace("# Una regla", "# Una vieja regla"), encoding="utf-8")
        assert conservar(instalado, proyecto) == 0 and not propio.exists()
        editado = kit.replace("palabra:jwt, token,", "palabra:jwt, tarifas, token,").replace(
            "docker-compose*.yml | despliegue local | MEDIO", "docker-compose*.yml | despliegue local | ALTO")
        instalado.write_text(editado + "# Acordado con contabilidad\nsrc/fiscal/** | impuestos | ALTO\nsin formato\n", encoding="utf-8")
        assert conservar(instalado, proyecto) == 4
        guardado = propio.read_text(encoding="utf-8")
        assert guardado == CABECERA_PROPIA + """
docker-compose*.yml | despliegue local | ALTO
palabra:tarifas | autenticación | ALTO
# Acordado con contabilidad
src/fiscal/** | impuestos | ALTO
# no válida: sin formato
""", guardado
        assert all("NIVEL: ALTO" in nivel(r)[1] for r in ("docker-compose.yml", "src/tarifas.ts", "src/fiscal/iva.ts"))
        assert conservar(instalado, proyecto) == 0 and propio.read_text(encoding="utf-8") == guardado, "no se repite"
        instalado.write_text(kit + "src/nomina/** | nómina | ALTO\n", encoding="utf-8")
        assert conservar(instalado, proyecto) == 1
        assert propio.read_text(encoding="utf-8") == guardado + "\nsrc/nomina/** | nómina | ALTO\n"
        # Una regla que el kit ya no usa no es del usuario si el kit la dejó como retirada.
        nuevo = proyecto / "nuevo.conf"
        nuevo.write_text("#~ *vieja* | x | ALTO\n*actual* | x | ALTO\n", encoding="utf-8")
        instalado.write_text("*vieja* | x | ALTO\n*actual* | x | ALTO\n", encoding="utf-8")
        assert conservar(instalado, proyecto, nuevo) == 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    json_out = "--json" in args
    args = [a for a in args if a != "--json"]
    if "--self-test" in args:
        return self_test()
    if args[:1] == ["--conservar"] and len(args) == 3:
        n = conservar(Path(args[1]), Path(args[2]))
        if n:
            print(f"  ✓ Tus reglas de riesgo ({n}) → .specfounder/{CONF}: ahí se suman a las del kit y reinstalar no las toca")
        return 0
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
    propio = conf_propio(Path.cwd())
    try:
        propias = cargar_reglas(propio) if propio else []
        reglas = juntar(cargar_reglas(CONF_DEFAULT), propias)
    except ValueError as e:
        print(f"✗ Reglas de riesgo no válidas: {e}", file=sys.stderr)
        return 2
    r = clasificar(diff, reglas)
    r["reglas_propias"] = len(propias)
    if json_out:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"NIVEL: {r['nivel']}")
        for x in r["razones"]:
            print(f"  - {x}")
        de = f"las del kit y {len(propias)} de {propio}" if propias else "las del kit"
        print(f"  ({len(r['archivos'])} archivos, {r['lineas_anadidas']} líneas añadidas; reglas: {de})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
