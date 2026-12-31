#!/usr/bin/env python3
"""validar_commits.py — Barrera de commits de SpecFounder (mensajes limpios, sin atribución de IA y sin secretos).

Modos:
  validar_commits.py <archivo-mensaje>     # hook commit-msg: valida el mensaje
  validar_commits.py --contenido           # hook pre-commit: busca secretos en lo que va a entrar
  validar_commits.py --hook-claude         # hook PreToolUse: las dos cosas, antes de que Claude haga el commit
  validar_commits.py --rango BASE..HEAD    # CI: valida los mensajes del rango, sin los de merge
  validar_commits.py --self-test           # verificación P0 de instalación

Reglas del mensaje (Conventional Commits en español, política del proyecto destino):
  tipo(alcance)?: descripción
  - tipo en: feat fix refactor perf test docs security chore
  - descripción: minúscula inicial, sin punto final, <=72 chars, no vacía
  - sin metadatos de autoría de IA (Co-Authored-By, Signed-off-by, "Generated with", 🤖) — política adoptada por el proyecto destino

Reglas del contenido (solo lo que el commit añade; el valor encontrado nunca se imprime):
  - claves privadas, claves de AWS, tokens (sk-, gh*_, xox*-), JWT y archivos .env (no .env.example)
  - contraseñas, tokens y claves escritas junto a su nombre; si el valor es de ejemplo, basta con
    decirlo en la misma línea («# ejemplo»)

Todas las reglas viven aquí: los hooks de git y validate-commit.sh solo llaman a este archivo.
Se instala con scripts/install-claude-code.sh --con-barrera.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

TIPOS = {"feat", "fix", "refactor", "perf", "test", "docs", "security", "chore"}
PATRON = re.compile(r"^(feat|fix|refactor|perf|test|docs|security|chore)(\([a-z0-9_.-]+\))?: (.+)$")
AUTORIA = re.compile(r"co-authored-by|signed-off-by|generated with|🤖", re.IGNORECASE)
AVISO_AUTORIA = "el mensaje contiene metadatos de autoría de IA (política del proyecto: sin atribución)"
# hash, padres y mensaje de cada commit; \x1e separa commits y \x00 sus tres campos
FORMATO_LOG = "%H%x00%P%x00%B%x1e"

# Secretos con forma propia: se bloquean siempre. El `(?=[\w-]*\d)` descarta los de plantilla
# («sk-tu-clave-va-aqui»): los de verdad los genera una máquina y llevan números.
CON_FORMA = (
    ("clave privada",
     re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY(?: BLOCK)?-----(?=\s*$|(?:\s|\\[nr])*[\w+/=]{16})")),
    ("clave de acceso de AWS",
     re.compile(r"(?<![A-Za-z0-9])A[KS]IA(?![A-Z0-9]{9}EXAMPLE)[A-Z0-9]{16}(?![A-Za-z0-9])")),
    ("token de API",
     re.compile(r"(?<![\w-])(?:sk-|gh[pousr]_|github_pat_|xox[baprs]-)(?=[\w-]*\d)[\w-]{20,}")),
    ("JWT", re.compile(r"(?<![\w-])eyJ[\w-]{10,}\.eyJ[\w-]{10,}")),
)
# Credencial reconocible solo por el nombre que la acompaña: nombre, comilla de apertura y valor.
CREDENCIAL = re.compile(
    r"(passw(?:or)?d|contrase[nñ]a|pepper|secret|token|api[_-]?key"
    r"|(?:secret|access|private|app|encryption|signing)[_-]?key)"
    r"\\?[\"'`]?(?:\s*:\s*[\w\[\]]+(?=\s*=))?\s*(?::=|=>|[:=])\s*"
    r"((?:[bru]{0,2}\\?[\"'`])?)([^\s\"'`<>(){}$,;\\](?:[^\s\"'`<>(){}$,;\\]|\$(?![{(])){15,})", re.IGNORECASE)
DE_EJEMPLO = re.compile(r"ejemplo|example|placeholder|xxxx|cambia|change[_ -]?(?:me|this)", re.IGNORECASE)  # en la línea
DE_PRUEBA = re.compile(r"test|fake|dummy|mock|sample|prueba|your[_-]|tu[_-]", re.IGNORECASE)  # en el valor
DIRECCION = re.compile(r"(?:~|\.{1,2})?/|[a-z][a-z0-9+.-]*://", re.IGNORECASE)  # ruta de archivo o URL
# Reglas de un formulario («required|string|min:8»): dicen cómo debe ser la contraseña, no cuál es.
REGLAS = re.compile(r"[a-z_]+(?::[^|]*)?(?:\|(?:[a-z_]+(?::[^|]*)?)?)+$")
# En código, un valor sin comillas es una variable o una llamada; en un .yml o un .env es el dato.
CODIGO = re.compile(r"\.(?:py|[cm]?[jt]sx?|php|rb|go|java|kts?|swift|cs|rs|cc?|cpp|h|hpp|scala|dart|vue|svelte|lua|exs?"
                    r"|tf|tfvars|hcl|gradle|groovy|sql)$", re.IGNORECASE)
ENV_REAL = re.compile(r"(?:^|/)\.env(?:(?:\.[\w-]+)?\.local)?$")
MAX_AVISOS = 10


class ErrorGit(Exception):
    """git no pudo responder: no es un repo, el rango no existe, tardó demasiado…"""


def git(args: list[str], carpeta: str | None = None, entorno: dict[str, str] | None = None) -> str:
    try:
        p = subprocess.run(["git", *args], cwd=carpeta, env=entorno, stdin=subprocess.DEVNULL,
                           capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ErrorGit(str(exc)) from exc
    if p.returncode:
        raise ErrorGit(p.stderr.decode("utf-8", "replace").strip())
    return p.stdout.decode("utf-8", "replace")


def hay_merge(carpeta: str | None = None) -> bool:
    try:
        return bool(git(["rev-parse", "-q", "--verify", "MERGE_HEAD"], carpeta))
    except ErrorGit:
        return False


# ── Mensaje ──────────────────────────────────────────────────────────────────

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
        errores.append(AVISO_AUTORIA)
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
            msg = fh.read()
    except OSError as exc:
        print(f"✗ no pude leer {ruta}: {exc}", file=sys.stderr)
        return 2
    if hay_merge():  # el asunto lo escribe git: no se le exige formato, como en --rango
        errores = [AVISO_AUTORIA] if AUTORIA.search(msg) else []
    else:
        errores = validar_mensaje(msg)
    avisar(errores)
    return 1 if errores else 0


def validar_rango(rango: str) -> int:
    try:
        out = git(["log", f"--format={FORMATO_LOG}", rango])
    except ErrorGit as exc:
        print(f"✗ rango inválido ({rango}): {exc}", file=sys.stderr)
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


# ── Contenido ────────────────────────────────────────────────────────────────

def secreto(linea: str, ruta: str) -> str | None:
    """Qué secreto deja a la vista la línea, o None."""
    for nombre, patron in CON_FORMA:
        if patron.search(linea):
            return nombre
    if DE_EJEMPLO.search(linea):
        return None
    for nombre, comilla, valor in CREDENCIAL.findall(linea):
        if not comilla and CODIGO.search(ruta):
            continue
        if DIRECCION.match(valor) or DE_PRUEBA.search(valor) or REGLAS.match(valor):
            continue
        # Un token lo genera una máquina y lleva números; una contraseña inventada, quizá no.
        if re.search(r"\d", valor) or nombre.lower().startswith(("pass", "contra", "pepper")):
            return "posible contraseña, token o clave (si el valor es de ejemplo, dilo en esa línea: «# ejemplo»)"
    return None


def secretos_del_diff(diff: str) -> list[str]:
    """«archivo:línea — qué es» de cada secreto en las líneas que añade un diff sin contexto (-U0)."""
    salida: list[str] = []
    ruta, numero, en_cabecera = "", 0, True
    for linea in diff.split("\n"):
        if linea.startswith("diff --git "):
            en_cabecera = True
        elif en_cabecera and linea.startswith("+++ "):
            ruta = linea[4:].rstrip("\t").strip('"')[2:]  # git cita los nombres raros y cierra con tabulador los que llevan espacios
        elif linea.startswith("@@ "):
            en_cabecera = False
            numero = int(linea.split("+", 1)[1].split(" ")[0].split(",")[0])
        elif not en_cabecera and linea.startswith("+"):
            que = secreto(linea[1:], ruta)
            if que:
                salida.append(f"{ruta}:{numero} — {que}")
            numero += 1
    return salida


def secretos_por_entrar(carpeta: str | None = None, entorno: dict[str, str] | None = None) -> list[str]:
    """Secretos que añade lo preparado para el commit. Las opciones anulan la configuración de cada persona."""
    def diff(*args: str) -> str:
        return git(["-c", "core.quotepath=off", "-c", "diff.relative=false", "diff", "--cached", "--diff-filter=d",
                    "--no-color", "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/", *args],
                   carpeta, entorno)

    def encontrados(*base: str) -> list[str]:
        return [f"{n} — archivo de entorno real: versiona solo .env.example"
                for n in diff("--name-only", "-z", *base).split("\0") if ENV_REAL.search(n)
                ] + secretos_del_diff(diff("-U0", *base))

    salida = encontrados()
    if salida and hay_merge(carpeta):  # lo que ya estaba en la otra rama no lo añade este merge
        otra = set(encontrados("MERGE_HEAD"))
        salida = [s for s in salida if s in otra]
    return salida


def avisar(motivos: list[str]) -> None:
    for m in motivos[:MAX_AVISOS]:
        print(f"BLOQUEADO: {m}", file=sys.stderr)
    if len(motivos) > MAX_AVISOS:
        print(f"… y {len(motivos) - MAX_AVISOS} más", file=sys.stderr)


def validar_contenido() -> int:
    try:
        encontrados = secretos_por_entrar()
    except ErrorGit as exc:
        print(f"✗ no pude revisar el contenido del commit: {exc}", file=sys.stderr)
        return 2
    avisar(encontrados)
    if encontrados:
        print("Saca esos datos del commit y guárdalos fuera del repo; si ya se publicaron, cámbialos.", file=sys.stderr)
        return 1
    return 0


# ── Hook de Claude: qué commit haría la orden que va a ejecutar ──────────────

HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w+)\1([^\n]*)\n(.*?)^[ \t]*\2[ \t]*$", re.DOTALL | re.MULTILINE)
OPERADORES = ";&|()`\n<>"
GIT_CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
COMMIT_CON_VALOR = {"--message", "--file", "--author", "--date", "--template", "--trailer", "--cleanup", "--fixup",
                    "--squash", "--reuse-message", "--reedit-message", "--pathspec-from-file"}


def leer_commit(args: list[str]) -> tuple[list[str], list[list[str]]]:
    """De los argumentos de `git commit`: los textos del mensaje y los `git add` a los que equivalen -a y las rutas."""
    textos: list[str] = []
    rutas: list[str] = []
    todo = False
    resto = iter(args)
    for a in resto:
        if a == "--":
            rutas += resto
        elif a.startswith("--"):
            nombre, igual, valor = a.partition("=")
            if nombre in COMMIT_CON_VALOR and not igual:
                valor = next(resto, "")
            if nombre in ("--message", "--trailer"):
                textos.append(valor)
            todo = todo or nombre == "--all"
        elif a.startswith("-") and len(a) > 1:
            for i, letra in enumerate(a[1:], start=2):  # -am "texto" son dos opciones y un valor
                if letra in "mFCct":
                    valor = a[i:] or next(resto, "")
                    if letra == "m":
                        textos.append(valor)
                    break
                if letra in "Su":  # su valor es opcional y va pegado
                    break
                todo = todo or letra == "a"
        elif "\x00" not in a:
            rutas.append(a)
    return textos, ([["-u", ":/"]] if todo else []) + ([["--", *rutas]] if rutas else [])


def commits_de(orden: str, carpeta: str) -> list[tuple[str, list[tuple[str, list[str]]], str]]:
    """Cada `git commit` de una orden de shell: su carpeta, los `git add` que lo preparan y su mensaje."""
    cuerpos: list[str] = []

    def apartar(m: re.Match[str]) -> str:  # un heredoc puede llevar comillas sueltas: se lee aparte
        cuerpos.append(m.group(4))
        return f"\x00{len(cuerpos) - 1}\x00{m.group(3)}\n"

    lector = shlex.shlex(HEREDOC.sub(apartar, orden).replace("\\\n", " "), posix=True, punctuation_chars=OPERADORES)
    lector.whitespace, lector.whitespace_split, lector.commenters = " \t\r", True, ""
    ordenes: list[list[str]] = [[]]
    es_destino = False
    try:
        for palabra in lector:
            if es_destino:  # tras una redirección va su archivo, no un argumento de la orden
                es_destino = False
            elif palabra and set(palabra) <= set(OPERADORES):
                es_destino = bool(set(palabra) & set("<>"))
                if not es_destino:
                    ordenes.append([])
                elif ordenes[-1] and ordenes[-1][-1].isdigit():  # el 2 de «2>»
                    ordenes[-1].pop()
            else:
                ordenes[-1].append(palabra)
    except ValueError:  # comillas que no cierran: ante la duda, se mira todo lo que hay por confirmar
        dudosa = re.search(r"\bgit\b.*\bcommit\b", orden, re.DOTALL)
        return [(carpeta, [(carpeta, ["-A", ":/"])], orden)] if dudosa else []

    salida: list[tuple[str, list[tuple[str, list[str]]], str]] = []
    anadidos: list[tuple[str, list[str]]] = []
    for o in ordenes:
        if o[:1] == ["cd"] and len(o) > 1:
            carpeta = os.path.join(carpeta, os.path.expanduser(o[1]))
            continue
        i = next((n for n, p in enumerate(o) if os.path.basename(p) == "git"), len(o)) + 1
        aqui = carpeta
        while i < len(o) and o[i].startswith("-"):
            if o[i] == "-C" and i + 1 < len(o):
                aqui = os.path.join(aqui, os.path.expanduser(o[i + 1]))
            i += 2 if o[i] in GIT_CON_VALOR else 1
        verbo, args = (o[i], o[i + 1:]) if i < len(o) else ("", [])
        if verbo in ("add", "stage"):
            anadidos.append((aqui, args))
        elif verbo == "commit":
            textos, propios = leer_commit(args)
            textos += [cuerpos[int(n)] for a in args for n in re.findall("\x00(\\d+)\x00", a)]
            salida.append((aqui, anadidos + [(aqui, p) for p in propios], "\n".join(textos)))
    return salida


def ensayar(carpeta: str, anadidos: list[tuple[str, list[str]]]) -> list[str]:
    """Secretos que metería el commit. Los `git add` de la orden aún no se han ejecutado: se ensayan en
    una copia del índice, sin tocar el repo."""
    indice, objetos = (os.path.abspath(os.path.join(carpeta, git(["rev-parse", "--git-path", x], carpeta).strip()))
                       for x in ("index", "objects"))
    with tempfile.TemporaryDirectory() as tmp:
        copia = {**os.environ, "GIT_INDEX_FILE": os.path.join(tmp, "index"), "GIT_OBJECT_DIRECTORY": tmp,
                 "GIT_ALTERNATE_OBJECT_DIRECTORIES": objetos}
        if os.path.exists(indice):
            shutil.copyfile(indice, copia["GIT_INDEX_FILE"])
        for donde, args in anadidos:
            try:
                git(["add", *args], donde, copia)
            except ErrorGit:
                pass  # p. ej. una variable que aquí no se expande: lo verá el pre-commit
        return secretos_por_entrar(carpeta, copia)


def revisar_orden(evento: dict) -> list[str]:
    """Motivos para no dejar que Claude ejecute la orden; vacío si puede."""
    carpeta = evento.get("cwd") or os.getcwd()
    raiz = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or carpeta).rstrip(os.sep) + os.sep

    def dentro(ruta: str) -> bool:
        return (os.path.realpath(ruta) + os.sep).startswith(raiz)

    motivos: list[str] = []
    for donde, anadidos, mensaje in commits_de(str((evento.get("tool_input") or {}).get("command", "")), carpeta):
        if not dentro(donde):
            continue  # el commit es de otro repo, que tendrá su propia política
        if AUTORIA.search(mensaje):
            motivos.append(AVISO_AUTORIA)
        try:
            motivos += ensayar(donde, [a for a in anadidos if dentro(a[0])])
        except (ErrorGit, OSError):
            pass  # la carpeta no existe o no es un repo: el propio commit lo dirá
    return motivos


def hook_claude() -> int:
    try:
        evento = json.load(sys.stdin)
    except ValueError:
        return 0
    motivos = revisar_orden(evento) if isinstance(evento, dict) else []
    avisar(motivos)
    return 2 if motivos else 0  # 2 es el código con el que Claude Code no ejecuta la orden


# ── Self-test ────────────────────────────────────────────────────────────────

# Partidos a propósito: enteros, la barrera se bloquearía a sí misma al versionarla.
_AL_AZAR = "Zx81kLm20Pq93vRt" * 2
_CLAVE_PRIVADA = "-----BEGIN " + "RSA PRIVATE KEY-----\nMIIE" + _AL_AZAR + "\n"
_AWS = "AKIA" + "Q7RS" * 4
_JWT = "eyJ" + _AL_AZAR + ".eyJ" + _AL_AZAR + ".firma"
CASOS_CONTENIDO = [
    # (archivo, contenido, parte del aviso esperado — vacío = debe pasar)
    ("claves/servidor.pem", _CLAVE_PRIVADA, "claves/servidor.pem:1 — clave privada"),
    ("cuenta.json", '{"k": "' + _CLAVE_PRIVADA.replace("\n", "\\n") + '"}\n', "clave privada"),
    ("app.py", "x = 1\nid = '" + _AWS + "'\n", "app.py:2 — clave de acceso de AWS"),
    ("con espacio/ñu.js", "llamar('ghp_" + _AL_AZAR + "')\n", "con espacio/ñu.js:1 — token de API"),
    ("a.md", "usa sk-" + _AL_AZAR + "\n", "token de API"),
    ("b.md", "Authorization: Bearer " + _JWT + "\n", "JWT"),
    (".env", "DEPURAR=1\n", ".env — archivo de entorno real"),
    ("api/.env.production.local", "DEPURAR=1\n", "archivo de entorno real"),
    ("c.yml", "password: " + _AL_AZAR + "\ntitulo: <h1> de example\n", "c.yml:1 — posible contraseña"),
    ("d.yml", "AWS_SECRET_ACCESS_KEY: " + _AL_AZAR + "\n", "posible contraseña"),
    ("ajustes.py", "jwt_secret: str = '" + _AL_AZAR + "'\n", "posible contraseña"),
    ("e.php", "'password' => '" + "CaballoCorrectoGrapa" + "',\n", "posible contraseña"),
    ("l.toml", 'password = "' + 'Entr4da$Segura!2031' + '"\n', "posible contraseña"),
    ("m.tf", 'password = "' + _AL_AZAR + '"\n', "posible contraseña"),
    ("n.php", "'password' => 'clave|" + _AL_AZAR + "',\n", "posible contraseña"),
    (".env.example", "TOKEN=\nAPI_KEY=tu-clave-2-va-aqui-dentro\nDB_PASSWORD=cambia-esta-contrasena\n", ""),
    ("f.py", "token = leer_token_de_la_peticion_v2(peticion)\nsecret: ServicioDeSecretosV2 = crear()\n", ""),
    ("g.css", ".task-list-item-checkbox-label-2 { color: red }\n", ""),
    ("app/Reglas.php", "'password' => 'required|string|min:8|confirmed',\n'token' => 'required|string|max:255',\n"
                       "'password' => 'required|min:8|regex:/^(?=.*[a-z]).+$/|confirmed',\n", ""),
    ("o.tf", "password = data.aws_secretsmanager_secret_version.db.secret_string\n", ""),
    ("p.gradle", 'password = project.findProperty("claveDeFirma")\n', ""),
    ("q.sql", "WHERE u.password = nuevos.resumen_de_la_clave_2\n", ""),
    ("h.yml", "token: ${{ secrets.TOKEN_DE_DESPLIEGUE_2 }}\ntoken: https://servicio.invalid/oauth2/token\n"
              "secret: /run/secrets/clave_de_la_base_2\ntoken: $TOKEN_DE_DESPLIEGUE_2\n", ""),
    ("i.yml", "password: " + _AL_AZAR + "  # ejemplo\n", ""),
    ("j.md", "La clave AKIAIOSFODNN7EXAMPLE es la de la documentación de AWS.\n", ""),
    ("k.js", "const inicio = '-----BEGIN " + "PRIVATE KEY-----'\n", ""),
]


def self_test() -> int:
    fallos: list[str] = []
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
    for msg, esperado in casos:
        errores = [e.lower() for e in validar_mensaje(msg)]
        if esperado:
            ok = errores and all(any(e in err for err in errores) for e in esperado)
        else:
            ok = not errores
        if not ok:
            fallos.append(f"mensaje {msg!r}: errores={errores}")
    # --rango: el commit inicial y los de un padre se validan; los de merge, no
    raw = ("1\x00\x00feat: inicial\n\x1e\n"
           "2\x001 0\x00Merge branch 'x' into 'develop'\n\x1e\n"
           "3\x001\x00feat: siguiente\n\x1e\n")
    if [h for h, _ in commits_a_validar(raw)] != ["1", "3"]:
        fallos.append("--rango: los commits de merge deben quedar fuera")
    fallos += _probar_en_un_repo()
    for f in fallos:
        print(f"✗ self-test falló en {f}", file=sys.stderr)
    if fallos:
        print(f"✗ {len(fallos)} casos fallidos", file=sys.stderr)
        return 1
    print("✓ self-test OK")
    return 0


def _probar_en_un_repo() -> list[str]:
    """Contenido y órdenes de Claude contra repos temporales, sin la configuración de git de la persona."""
    for clave in [k for k in os.environ if k.startswith("GIT_")] + ["CLAUDE_PROJECT_DIR"]:
        os.environ.pop(clave, None)
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="p", GIT_AUTHOR_EMAIL="p@p",
                      GIT_COMMITTER_NAME="p", GIT_COMMITTER_EMAIL="p@p")
    fallos: list[str] = []

    def escribir(raiz: str, ruta: str, texto: str) -> None:
        os.makedirs(os.path.dirname(os.path.join(raiz, ruta)), exist_ok=True)
        with open(os.path.join(raiz, ruta), "w", encoding="utf-8", newline="") as fh:
            fh.write(texto)

    with tempfile.TemporaryDirectory() as d:
        git(["init", "-q", d])
        for ruta, texto, _ in CASOS_CONTENIDO:
            escribir(d, ruta, texto)
        git(["add", "-A", "-f"], d)
        avisos = secretos_por_entrar(d)
        for ruta, _, esperado in CASOS_CONTENIDO:
            suyos = [a for a in avisos if a.startswith((f"{ruta}:", f"{ruta} "))]
            if not any(esperado in a for a in suyos) if esperado else suyos:
                fallos.append(f"contenido de {ruta}: esperaba {esperado or 'que pasara'} y dio {suyos or 'nada'}")
        if any(v in a for a in avisos for v in (_AL_AZAR, _AWS)):
            fallos.append("contenido: un aviso imprime el valor del secreto")
        git(["commit", "-q", "-m", "x"], d)
        git(["rm", "-q", "--cached", ".env", "claves/servidor.pem"], d)
        if secretos_por_entrar(d):
            fallos.append("contenido: retirar un secreto del repo debe estar permitido")

    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as otro:
        git(["init", "-q", otro])
        escribir(otro, "nuevo.pem", _CLAVE_PRIVADA)
        git(["add", "-A"], otro)
        git(["init", "-q", d])
        escribir(d, "sub/limpio.py", "x = 1\n")
        escribir(d, "sub/seguido.py", "x = 1\n")
        git(["add", "-A"], d)
        git(["commit", "-q", "-m", "x"], d)
        escribir(d, "sub/seguido.py", "id = '" + _AWS + "'\n")
        escribir(d, "nuevo.pem", _CLAVE_PRIVADA)
        firma = "Co-Authored-" + "By: Bot <b@b>"
        for orden, esperado in [
            ("git add nuevo.pem && git commit -m 'feat: x'", "clave privada"),
            ("git add . >/dev/null 2>&1\ngit commit -m 'feat: x' 2>&1 | tail -3", "clave privada"),
            ("cd sub && git add seguido.py && git commit -m 'feat: x'", "AWS"),
            ("git commit -am 'feat: x'", "AWS"),
            ("git -C sub add seguido.py && git -C sub commit -m 'feat: x'", "AWS"),
            ("git -c user.name=p commit -m 'feat: x' sub/seguido.py", "AWS"),
            ("git commit --no-verify -m 'feat: x' -- sub", "AWS"),
            ("git commit -am \"no cierra", "AWS"),
            ("git commit -F - <<'FIN'\nfeat: no toca l'índice\n\n" + firma + "\nFIN", "autoría"),
            ("git commit -m \"$(cat <<'FIN'\nfeat: x\n\n" + firma + "\nFIN\n)\"", "autoría"),
            ("git commit -m 'feat: x' --trailer '" + firma + "'", "autoría"),
            ("git commit -m 'feat: x'", ""),
            ("git add sub/limpio.py && git commit -m 'feat: quita el -a y el git add .'", ""),
            ("git commit -m 'feat: x' && git log -1 | grep -i '" + firma[:14] + "'", ""),
            (f"cd {otro} && git commit -m 'feat: x'", ""),
            (f"cd {otro} && git add . && cd {d} && git commit -m 'feat: x'", ""),
            ("echo 'luego: git commit -am x'; git log --oneline", ""),
        ]:
            motivos = revisar_orden({"cwd": d, "tool_input": {"command": orden}})
            if not any(esperado in m for m in motivos) if esperado else motivos:
                fallos.append(f"orden {orden!r}: esperaba {esperado or 'que pasara'} y dio {motivos or 'nada'}")
        if git(["diff", "--cached", "--name-only"], d):
            fallos.append("órdenes: ensayar el commit no debe tocar el índice del repo")
    return fallos


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    if args[0] == "--self-test":
        return self_test()
    if args[0] == "--contenido":
        return validar_contenido()
    if args[0] == "--hook-claude":
        return hook_claude()
    if args[0] == "--rango":
        if len(args) < 2:
            print("uso: --rango BASE..HEAD", file=sys.stderr)
            return 2
        return validar_rango(args[1])
    return validar_archivo(args[0])


if __name__ == "__main__":
    sys.exit(main())
