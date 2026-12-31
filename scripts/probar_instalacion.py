#!/usr/bin/env python3
"""probar_instalacion.py — prueba de extremo a extremo de los instaladores, sobre todo de install-claude-code.sh.

Uso:
  probar_instalacion.py [RAIZ]      RAIZ = copia del kit que se prueba (por defecto, este repo)
  probar_instalacion.py --self-test lo mismo, sobre este repo

Instala el kit en proyectos temporales y comprueba lo que solo se ve una vez instalado:
  - los hooks de settings.json funcionan desde una subcarpeta y con espacios en la ruta
  - la barrera frena un secreto se haga como se haga el commit, y deja pasar todo lo demás
  - reinstalar sobre una versión anterior corrige sus hooks sin tocar lo que es del usuario
  - las reglas de riesgo que el usuario añadió siguen valiendo tras reinstalar, también con instalar.py
  - la sesión se guarda y se retoma con la copia instalada, y en Claude Code el hook avisa si falta guardar

Exit 0 si todo pasa, 1 si hay fallos.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# Comandos que escribía el instalador hasta la v2.7.0.
TABLERO_ANTIGUO = '"python3 .claude/specfounder/scripts/tablero.py hook"'
BARRERA_ANTIGUA = '"bash .claude/hooks/validate-commit.sh"'
# Partida a propósito: entera, la barrera bloquearía este archivo.
CLAVE_PRIVADA = "-----BEGIN " + "PRIVATE KEY-----\nMIIE" + "Zx81kLm2" * 8 + "\n"
# Ni la configuración de git ni el proyecto de quien lanza la prueba influyen en ella.
ENTORNO = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CLAUDE_", "PYTHON"))}
ENTORNO.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="p", GIT_AUTHOR_EMAIL="p@p",
               GIT_COMMITTER_NAME="p", GIT_COMMITTER_EMAIL="p@p")

Resultado = list[tuple[bool, str]]


def correr(orden: str, carpeta: Path, entrada: str = "", **variables: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(orden, shell=True, cwd=carpeta, input=entrada, env={**ENTORNO, **variables},
                          capture_output=True, text=True)


def instalar(kit: Path, proyecto: Path, *opciones: str) -> str:
    p = subprocess.run(["bash", str(kit / "scripts" / "install-claude-code.sh"), str(proyecto), *opciones],
                       env=ENTORNO, capture_output=True, text=True)
    assert p.returncode == 0, f"el instalador falló: {p.stderr[-400:]}"
    return p.stdout + p.stderr


def lanzar_hook(comando: str, proyecto: Path, desde: Path, **evento) -> int:
    """Ejecuta un hook como Claude Code: en la carpeta actual y con CLAUDE_PROJECT_DIR."""
    return correr(comando, desde, json.dumps({"cwd": str(desde), **evento}), CLAUDE_PROJECT_DIR=str(proyecto)).returncode


def instalacion_nueva(kit: Path, base: Path) -> Resultado:
    proyecto = base / "mi proyecto"
    sub = proyecto / "src"
    sub.mkdir(parents=True)
    correr("git init -q -b main", proyecto)
    instalar(kit, proyecto, "--con-barrera")
    (proyecto / ".specfounder").mkdir()
    hooks = json.loads((proyecto / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
    comandos = [(ev, g.get("matcher", ""), h["command"]) for ev, grupos in hooks.items() for g in grupos for h in g["hooks"]]
    r: Resultado = []

    tablero = [(ev, c) for ev, _, c in comandos if "tablero.py" in c]
    codigos = {ev: lanzar_hook(c, proyecto, sub, hook_event_name=ev, prompt="especifica un sistema de gastos",
                               tool_name="AskUserQuestion", tool_input={}) for ev, c in tablero}
    r.append((len(tablero) == 7 and not any(codigos.values()),
              f"los 7 hooks del tablero terminan bien desde una subcarpeta (códigos: {codigos})"))
    r.append(((proyecto / ".specfounder" / "TABLERO.md").is_file() and not (sub / ".specfounder").exists(),
              "el tablero se escribe en la raíz del proyecto"))

    c = correr("git add -A && git commit -q -m 'chore: instalar specfounder'", proyecto)
    r.append((c.returncode == 0, f"la barrera deja versionar el propio kit instalado ({c.stderr.strip()[:200] or 'sin avisos'})"))

    # Capa 1: hooks de git. Cada forma de hacer el commit, con un secreto dentro.
    def intentar(orden: str) -> bool:
        """True si el commit se frenó; deja el repo como estaba."""
        antes = correr("git rev-parse HEAD", proyecto).stdout
        correr(orden, sub)
        frenado = correr("git rev-parse HEAD", proyecto).stdout == antes
        correr("git reset -q --hard " + antes.strip() + " && git clean -fdq", proyecto)
        return frenado

    (sub / "a.py").write_text("x = 1\n", encoding="utf-8")
    correr("git add -A && git commit -q -m 'feat: base'", proyecto)
    for orden in ("git add . && git commit -m 'feat: x'", "git commit -am 'feat: x'", "git commit -m 'feat: x' a.py",
                  "git add . && git -C .. commit -m 'feat: x'"):
        (sub / "a.py").write_text(CLAVE_PRIVADA, encoding="utf-8")
        r.append((intentar(orden), f"git frena una clave privada con `{orden}`"))
    (proyecto / ".env").write_text("DEPURAR=1\n", encoding="utf-8")
    r.append((intentar("git add -f ../.env && git commit -m 'feat: x'"), "git frena un .env en la raíz"))
    (sub / "a.py").write_text("x = 2\n", encoding="utf-8")
    r.append((not intentar("git commit -am 'feat: x'"), "git deja pasar un commit limpio"))
    correr("git switch -qc rama && echo 1 > b && git add b && git commit -qm 'feat: b' && git switch -q main"
           " && echo 1 > c && git add c && git commit -qm 'feat: c'", proyecto)
    m = correr("git merge -q --no-ff rama", proyecto)
    r.append((m.returncode == 0, f"git deja pasar un merge ({m.stderr.strip()[:160] or 'sin avisos'})"))

    # Capa 2: hook de Claude, en un clon donde los hooks de git no están activados.
    correr("git config --unset core.hooksPath", proyecto)
    barrera = next(c for _, matcher, c in comandos if matcher == "Bash")
    (sub / "clave.pem").write_text(CLAVE_PRIVADA, encoding="utf-8")
    for orden, esperado in (("git add clave.pem && git commit -m 'feat: x'", 2),
                            ("git -C .. add -A && git -C .. commit --no-verify -m 'feat: x'", 2),
                            ("git commit -m 'feat: x'", 0), ("ls commits", 0)):
        codigo = lanzar_hook(barrera, proyecto, sub, tool_name="Bash", tool_input={"command": orden})
        r.append((codigo == esperado, f"el hook de Claude responde {esperado} a `{orden}` desde una subcarpeta (dio {codigo})"))
    (proyecto / ".githooks" / "validar_commits.py").unlink()
    codigo = lanzar_hook(barrera, proyecto, sub, tool_name="Bash", tool_input={"command": "git commit -m 'feat: x'"})
    r.append((codigo == 2, f"con la barrera a medio instalar, el hook de Claude avisa en vez de callar (dio {codigo})"))
    return r


def reinstalacion(kit: Path, base: Path) -> Resultado:
    proyecto = base / "antiguo"
    (proyecto / ".claude").mkdir(parents=True)
    (proyecto / ".githooks").mkdir()
    (proyecto / ".githooks" / "validar_commits.py").write_text("# versión anterior\n", encoding="utf-8")
    ajustes = proyecto / ".claude" / "settings.json"
    antes = ('{\n\t"permissions": {"allow": ["Bash(ls:*)"]},\r\n\t"hooks": {\n'
             '\t\t"Stop": [{"hooks": [{"type": "command", "command": ' + TABLERO_ANTIGUO + '}]}],\n'
             '\t\t"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": ' + BARRERA_ANTIGUA + '},'
             ' {"type": "command", "command": "bash .claude/hooks/propio.sh"}]}]\n\t}\n}\n')
    ajustes.write_bytes(antes.encode("utf-8"))
    salida = instalar(kit, proyecto)
    ahora = ajustes.read_bytes().decode("utf-8")
    esperado = antes.replace(TABLERO_ANTIGUO, r'"python3 \"${CLAUDE_PROJECT_DIR}\"/.claude/specfounder/scripts/tablero.py hook"')
    esperado = esperado.replace(BARRERA_ANTIGUA, r'"bash \"${CLAUDE_PROJECT_DIR}\"/.claude/hooks/validate-commit.sh"')
    instalar(kit, proyecto)
    return [
        (ahora == esperado, "reinstalar corrige los hooks antiguos y no cambia nada más de settings.json"),
        (ajustes.read_bytes().decode("utf-8") == ahora, "reinstalar otra vez no cambia nada"),
        ("--con-barrera" in salida, "reinstalar sin --con-barrera avisa de que la barrera es de otra versión"),
    ]


def hooks_propios(kit: Path, base: Path) -> Resultado:
    proyecto = base / "propio"
    (proyecto / ".githooks").mkdir(parents=True)
    correr("git init -q", proyecto)
    propio = "#!/bin/sh\necho propio\n"
    (proyecto / ".githooks" / "pre-commit").write_text(propio, encoding="utf-8")
    salida = instalar(kit, proyecto, "--con-barrera")
    return [
        ((proyecto / ".githooks" / "pre-commit").read_text(encoding="utf-8") == propio, "no se pisa un pre-commit del usuario"),
        ("validar_commits.py\" --contenido" in salida, "y se le indica la línea que debe añadir"),
        ((proyecto / ".githooks" / "commit-msg").is_file(), "el commit-msg que faltaba sí se crea"),
    ]


def instaladores(kit: Path) -> tuple[tuple[str, str, str], ...]:
    """De cada instalador: su nombre, dónde deja los scripts y la orden que instala en la carpeta actual."""
    return (("install-claude-code.sh", ".claude/specfounder/scripts", f'bash "{kit}/scripts/install-claude-code.sh" .'),
            ("instalar.py", ".specfounder/scripts", f'"{sys.executable}" "{kit}/scripts/instalar.py" cursor .'))


def reglas_de_riesgo(kit: Path, base: Path) -> Resultado:
    salida: Resultado = []
    for nombre, scripts, orden in instaladores(kit):
        proyecto = base / f"reglas con {nombre}"
        proyecto.mkdir()
        correr(orden, proyecto)
        conf = proyecto / scripts / "rutas-sensibles.conf"
        with conf.open("a", encoding="utf-8") as f:
            f.write("src/fiscal/** | impuestos | ALTO\n")
        p = correr(orden, proyecto)
        riesgo = correr(f"python3 {scripts}/clasificar_riesgo.py", proyecto, "+++ b/src/fiscal/iva.ts\n@@ -0,0 +1 @@\n+x\n")
        salida += [
            (p.returncode == 0 and "NIVEL: ALTO" in riesgo.stdout, f"{nombre}: una regla de riesgo del usuario sigue valiendo al reinstalar"),
            (".specfounder/rutas-sensibles.conf" in p.stdout, f"{nombre}: y se le dice dónde ha quedado"),
            (conf.read_bytes() == (kit / "scripts" / conf.name).read_bytes(), f"{nombre}: el conf del kit queda renovado"),
        ]
    return salida


def guardado(kit: Path, base: Path) -> Resultado:
    r: Resultado = []
    for nombre, scripts, orden in instaladores(kit):
        proyecto = base / f"sesión con {nombre}"
        sub = proyecto / "src"
        sub.mkdir(parents=True)
        correr(orden, proyecto)
        cursor, diario = (proyecto / ".specfounder" / f for f in ("session.md", "journal.md"))

        def guardar(texto: str, desde: Path = proyecto) -> subprocess.CompletedProcess[str]:
            return correr(f"python3 \"{proyecto}/{scripts}/sesion.py\" guardar <<'SESION'\n{texto}\nSESION", desde)

        p = guardar("evento: SEL · domain=software\ndomain: software\nmethodology: generic-sdd\nproject_mode: nuevo\n"
                    "current_question_id: S2.R1\n\n## Siguiente acción\n1. ¿Quién cierra la caja?")
        creada = p.returncode == 0 and "SOLO-APPEND" in diario.read_text(encoding="utf-8") and "observabilidad:" in cursor.read_text(encoding="utf-8")
        r.append((creada, f"{nombre}: el primer guardado crea la sesión con las plantillas instaladas ({p.stderr.strip()[:160] or 'sin fallos'})"))
        p = guardar("evento: S2.R1 ✅ · el cajero\ncurrent_question_id: S2.R2\n\n## Siguiente acción\n2. ¿Y quién la revisa?", sub)
        t = correr(f"python3 ../{scripts}/sesion.py retomar", sub)
        r.append((p.returncode == t.returncode == 0 and "2. ¿Y quién la revisa?" in t.stdout and "S2.R1 ✅ · el cajero" in t.stdout
                  and not (sub / ".specfounder").exists(), f"{nombre}: se guarda y se retoma desde una subcarpeta"))
        r.append((not (proyecto / scripts / "__pycache__").exists(), f"{nombre}: guardar no deja archivos de Python en el proyecto"))
        if nombre == "instalar.py":
            continue

        # El aviso, con los hooks tal como quedan en settings.json
        hooks = json.loads((proyecto / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
        n = 0

        def hook(ev: str, **evento) -> str:
            nonlocal n
            n += 1
            orden = next(h["command"] for g in hooks[ev] for h in g["hooks"] if "tablero.py" in h["command"])
            datos = {"cwd": str(sub), "hook_event_name": ev, "session_id": "x", "tool_use_id": str(n), **evento}
            return correr(orden, sub, json.dumps(datos), CLAUDE_PROJECT_DIR=str(proyecto)).stdout

        consulta = {"tool_name": "AskUserQuestion", "tool_input": {"questions": [{"question": "¿?"}]}}
        callado = [hook("UserPromptSubmit", prompt="/retomar"), hook("PreToolUse", **consulta),
                   hook("PostToolUse", **consulta, tool_response={"answers": {"¿?": "a"}})]
        freno = json.loads(hook("PreToolUse", **consulta) or "{}").get("hookSpecificOutput", {})
        r.append((not any(callado) and freno.get("permissionDecision") == "deny" and f"`python3 {scripts}/sesion.py guardar`" in freno.get("permissionDecisionReason", ""),
                  f"el hook instalado frena la consulta siguiente a una respuesta sin guardar ({freno or 'no dijo nada'})"))
        hook("PostToolUse", **consulta, tool_response={"answers": {"¿?": "a"}})
        guardar("evento: S2.R2 ✅ · a\ncurrent_question_id: S2.R3\n\n## Siguiente acción\n3. ¿?")
        r.append((not hook("PreToolUse", **consulta), "y deja pasar la que llega después de guardar"))
    return r


def probar(kit: Path) -> Resultado:
    pruebas = (instalacion_nueva, reinstalacion, hooks_propios, reglas_de_riesgo, guardado)
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor() as hilos:
        tandas = [hilos.submit(p, kit, Path(d)) for p in pruebas]
        return [x for t in tandas for x in t.result()]


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--self-test"]
    resultados = probar(Path(args[0]).resolve() if args else RAIZ)
    fallos = [m for ok, m in resultados if not ok]
    for m in fallos:
        print(f"✗ {m}", file=sys.stderr)
    if fallos:
        print(f"✗ {len(fallos)} de {len(resultados)} comprobaciones de la instalación fallan", file=sys.stderr)
        return 1
    print(f"✓ self-test OK: {len(resultados)} comprobaciones de la instalación")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
