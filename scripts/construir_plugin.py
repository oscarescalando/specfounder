#!/usr/bin/env python3
"""construir_plugin.py — genera el plugin de Claude Code desde las fuentes canónicas del kit.

El plugin (`plugin/`) es un artefacto GENERADO, como EMPEZAR-AQUI o REFERENCIA: no se edita
a mano. Fuentes: comandos/*.claude-code.md → commands/, agents + emit_agent del instalador
(frontmatter model/tools/maxTurns) → agents/, skills/ → skills/, hooks del tablero +
gates → hooks.json + scripts/. La distribución como plugin evita correr el instalador:
una línea en el marketplace y el kit completo está en el proyecto.

Uso:
  construir_plugin.py            (re)genera plugin/ desde las fuentes
  construir_plugin.py --comprobar  regenera en temporal y compara: exit 1 si hay drift
  construir_plugin.py --self-test

Exit 0 bien · 1 drift · 2 uso incorrecto.
"""
from __future__ import annotations

import filecmp
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import validar_kit  # noqa: E402

PLUGIN = RAIZ / "plugin"
VERSION_RE = re.compile(r"\*\*Versión actual:\*\* `v([\d.]+)`")
COMENTARIO_INSTALL = re.compile(r"^\s*<!--.*?-->\s*\n", re.DOTALL | re.MULTILINE)

EVENTOS_TABLERO = {
    "SessionStart": {},
    "UserPromptSubmit": {},
    "PreToolUse": {"matcher": "Agent|Task|AskUserQuestion"},
    "PostToolUse": {"matcher": "AskUserQuestion|Skill|Write|Edit|NotebookEdit|TodoWrite|TaskCreate|TaskUpdate"},
    "SubagentStop": {},
    "Stop": {},
    "PreCompact": {},
}


RAIZ_PLUGIN = "${CLAUDE_PLUGIN_ROOT}"
PIEZAS = "|".join(re.escape(x) for x in validar_kit.REAPUNTAR)


def reapuntar(texto: str) -> str:
    """Rutas del kit → rutas del plugin, en los .md que Claude Code carga él mismo.

    Claude Code sustituye ${CLAUDE_PLUGIN_ROOT} por la ruta real en skills, comandos y agentes,
    así que funcionan sea cual sea la carpeta de trabajo. En los archivos que el modelo abre
    con Read (references/) NO se sustituye: esos conservan rutas relativas.
    """
    texto = re.sub(r"\.claude/specfounder/scripts/([\w-]+\.(?:py|conf))", rf'"{RAIZ_PLUGIN}/scripts/\1"', texto)
    texto = texto.replace(".claude/specfounder/scripts/", f"{RAIZ_PLUGIN}/scripts/")
    texto = re.sub(rf"(?:\.\./)+({PIEZAS})", rf"{RAIZ_PLUGIN}/specfounder/\1", texto)
    return re.sub(r"(?<![\w/])specfounder-v2/", f"{RAIZ_PLUGIN}/specfounder/", texto)


def version() -> str:
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    m = VERSION_RE.search(readme)
    return m.group(1) if m else "0.0.0"


def construir(destino: Path) -> list[str]:
    """Genera el árbol del plugin en `destino`. Devuelve la lista de rutas escritas."""
    escritos: list[str] = []
    kit = RAIZ / "specfounder-v2"
    inst = validar_kit.emit_agent_del_instalador((RAIZ / "scripts" / "install-claude-code.sh").read_text(encoding="utf-8"))

    # 1. Manifiesto
    (destino / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    manifiesto = {
        "name": "specfounder",
        "description": "SpecFounder v2 — fundación del spec (SDD) con memoria persistente + ciclo completo de implementación.",
        "version": version(),
        "author": {"name": "Ing. Oscar Lobo"},
    }
    f = destino / ".claude-plugin" / "plugin.json"
    f.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    escritos.append(str(f.relative_to(destino)))

    # 2. Comandos: las variantes claude-code sin el comentario de instalación manual
    (destino / "commands").mkdir(parents=True, exist_ok=True)
    for f_cmd in sorted((kit / "comandos").glob("*.claude-code.md")):
        nombre = f_cmd.name.replace(".claude-code.md", "")
        texto = reapuntar(COMENTARIO_INSTALL.sub("", f_cmd.read_text(encoding="utf-8")).lstrip())
        f = destino / "commands" / f"{nombre}.md"
        f.write_text(texto, encoding="utf-8")
        escritos.append(str(f.relative_to(destino)))

    # 3. Agentes: frontmatter emitido igual que el instalador, cuerpo desde agents/
    (destino / "agents").mkdir(parents=True, exist_ok=True)
    for nombre, a in sorted(inst.items()):
        src = kit / "agents" / a["src"]
        if not src.is_file():
            continue
        fm = (f"---\nname: {nombre}\ndescription: {a['desc']}\nmodel: {a['model']}\n"
              f"tools: {a['tools']}\nmaxTurns: {a['maxTurns']}\n---\n\n")
        f = destino / "agents" / f"{nombre}.md"
        f.write_text(fm + reapuntar(src.read_text(encoding="utf-8")), encoding="utf-8")
        escritos.append(str(f.relative_to(destino)))

    # 4. Skills: SKILL.md con rutas absolutas del plugin; references/ con rutas relativas
    for d in sorted((kit / "skills").glob("*/")):
        if not (d / "SKILL.md").is_file():
            continue
        shutil.copytree(d, destino / "skills" / d.name, dirs_exist_ok=True)
        for f_md in (destino / "skills" / d.name).rglob("*.md"):
            t = f_md.read_text(encoding="utf-8")
            t2 = reapuntar(t) if f_md.name == "SKILL.md" else re.sub(rf"(?:\.\./)+({PIEZAS})", r"../../../specfounder/\1", t)
            if t2 != t:
                f_md.write_text(t2, encoding="utf-8")
        escritos.append(f"skills/{d.name}/")

    # 4b. Kit referenciado: las skills reapuntan ../persistence etc. → plugin/specfounder/<pieza>
    (destino / "specfounder").mkdir(parents=True, exist_ok=True)
    for pieza in ("persistence", "domains", "methodologies", "agents", "monolith", "core"):
        shutil.copytree(kit / pieza, destino / "specfounder" / pieza, dirs_exist_ok=True)
    shutil.copy(kit / "RENDIMIENTO.md", destino / "specfounder" / "RENDIMIENTO.md")
    escritos.append("specfounder/")

    # 4c. Guía de usuario que lee /ayuda (misma posición que en la instalación por instalador)
    shutil.copy(RAIZ / "AYUDA.md", destino / "specfounder" / "AYUDA.md")
    escritos.append("specfounder/AYUDA.md")

    # 5. Hooks del tablero + scripts de gates (los comandos usan ${CLAUDE_PLUGIN_ROOT})
    raiz_plugin = "${CLAUDE_PLUGIN_ROOT}"
    hook_cmd = f'python3 "{raiz_plugin}/scripts/tablero.py" hook'
    (destino / "hooks").mkdir(parents=True, exist_ok=True)
    hooks = {"hooks": {ev: [{"hooks": [{"type": "command", "command": hook_cmd}], **({"matcher": m["matcher"]} if m.get("matcher") else {})}]
                       for ev, m in EVENTOS_TABLERO.items()}}
    f = destino / "hooks" / "hooks.json"
    f.write_text(json.dumps(hooks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    escritos.append(str(f.relative_to(destino)))
    (destino / "scripts").mkdir(parents=True, exist_ok=True)
    for s in ("validar_spec.py", "validar_preparacion.py", "riesgos.py", "observabilidad.py", "tareas.py", "plan.py",
              "clasificar_riesgo.py", "capacidad.py", "programa.py", "sesion.py", "spec_html.py",
              "tablero.py", "medir_sesiones.py", "rutas-sensibles.conf"):
        shutil.copy(RAIZ / "scripts" / s, destino / "scripts" / s)
        escritos.append(f"scripts/{s}")
    return escritos


def arbol(p: Path) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for f in sorted(p.rglob("*")):
        if f.is_file() and f.parent.name != "__pycache__":  # la deja Python al usar el plugin desde esta carpeta
            out[str(f.relative_to(p))] = f.read_bytes()
    return out


def comprobar() -> int:
    if not PLUGIN.is_dir():
        print("✗ plugin/ no existe — genera con construir_plugin.py", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as d:
        fresco = Path(d) / "plugin"
        construir(fresco)
        a, b = arbol(PLUGIN), arbol(fresco)
    solo_viejo = sorted(set(a) - set(b))
    solo_nuevo = sorted(set(b) - set(a))
    distintos = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    if solo_viejo or solo_nuevo or distintos:
        for x in solo_viejo:
            print(f"✗ sobra en plugin/: {x}")
        for x in solo_nuevo:
            print(f"✗ falta en plugin/: {x}")
        for x in distintos:
            print(f"✗ difiere del canónico: {x}")
        print("FAIL: plugin/ derivado — regenera con construir_plugin.py")
        return 1
    print(f"PASS: plugin/ al día con las fuentes ({len(a)} archivos)")
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory() as d:
        destino = Path(d) / "plugin"
        construir(destino)
        manifiesto = json.loads((destino / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        assert manifiesto["name"] == "specfounder" and re.match(r"\d+\.\d+\.\d+", manifiesto["version"]), manifiesto
        for cmd in ("iniciar", "retomar", "ayuda"):
            f = destino / "commands" / f"{cmd}.md"
            assert f.is_file() and not f.read_text(encoding="utf-8").startswith("<!--"), cmd
        ag = destino / "agents" / "sf-depurador.md"
        texto = ag.read_text(encoding="utf-8")
        assert texto.startswith("---\nname: sf-depurador\n") and "maxTurns: 40" in texto
        assert "Write" not in texto.split("---")[1].split("tools:")[1].split("\n")[0]
        assert len(list((destino / "agents").glob("*.md"))) == 11
        assert (destino / "skills" / "sf-implementar" / "SKILL.md").is_file()
        hooks = json.loads((destino / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        assert set(hooks["hooks"]) == set(EVENTOS_TABLERO)
        assert "${CLAUDE_PLUGIN_ROOT}" in hooks["hooks"]["Stop"][0]["hooks"][0]["command"]
        assert (destino / "scripts" / "tareas.py").is_file()
        assert (destino / "specfounder" / "AYUDA.md").is_file()
        # Toda ruta del plugin que citan skills, comandos y agentes existe, y no queda ninguna del instalador.
        for f in [*destino.glob("skills/*/SKILL.md"), *destino.glob("commands/*.md"), *destino.glob("agents/*.md")]:
            t = f.read_text(encoding="utf-8")
            assert ".claude/specfounder" not in t, f"{f.name}: ruta del instalador en el plugin"
            for ruta in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]*\w)", t):
                assert (destino / ruta).exists(), f"{f}: no existe {ruta}"
        # determinismo: dos construcciones son idénticas
        with tempfile.TemporaryDirectory() as d2:
            otro = Path(d2) / "plugin"
            construir(otro)
            assert arbol(destino) == arbol(otro)
            # y usar el plugin sin instalarlo no lo hace parecer distinto
            (otro / "scripts" / "__pycache__").mkdir()
            (otro / "scripts" / "__pycache__" / "tareas.pyc").write_bytes(b"x")
            assert arbol(destino) == arbol(otro)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if "--comprobar" in args:
        return comprobar()
    escritos = construir(PLUGIN)
    # plugin/ es generado: lo que ya no sale de las fuentes se retira.
    with tempfile.TemporaryDirectory() as d:
        construir(Path(d))
        vigentes = set(arbol(Path(d)))
    for viejo in sorted(set(arbol(PLUGIN)) - vigentes):
        (PLUGIN / viejo).unlink()
        print(f"  ↷ retirado {viejo}")
    print(f"✓ plugin/ generado ({len(escritos)} entradas, versión {version()}).")
    print("  Instálalo con: claude plugin install desde este repo, o añádelo a tu marketplace.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
