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
}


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
        texto = COMENTARIO_INSTALL.sub("", f_cmd.read_text(encoding="utf-8")).lstrip()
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
        f.write_text(fm + src.read_text(encoding="utf-8"), encoding="utf-8")
        escritos.append(str(f.relative_to(destino)))

    # 4. Skills: copia con los ../ y ../../ a piezas del kit reapuntados a plugin/specfounder/
    # (desde plugin/skills/<skill>/: ../../specfounder/<pieza> = la copia del kit en la raíz del plugin)
    ALT = "|".join(re.escape(x) for x in validar_kit.REAPUNTAR)
    RE_DOS = re.compile(r"\.\./\.\./(" + ALT + r")")          # ../../persistence → ../../specfounder/persistence
    RE_UNO = re.compile(r"(?<![\./])\.\./(" + ALT + r")")     # ../persistence   → ../../specfounder/persistence
    for d in sorted((kit / "skills").glob("*/")):
        if not (d / "SKILL.md").is_file():
            continue
        shutil.copytree(d, destino / "skills" / d.name, dirs_exist_ok=True)
        for f_md in (destino / "skills" / d.name).rglob("*.md"):
            t = f_md.read_text(encoding="utf-8")
            t2 = RE_UNO.sub(r"../../specfounder/\1", RE_DOS.sub(r"../../specfounder/\1", t))
            if t2 != t:
                f_md.write_text(t2, encoding="utf-8")
        escritos.append(f"skills/{d.name}/")

    # 4b. Kit referenciado: las skills reapuntan ../persistence etc. → plugin/specfounder/<pieza>
    (destino / "specfounder").mkdir(parents=True, exist_ok=True)
    for pieza in ("persistence", "domains", "methodologies", "agents", "monolith", "core"):
        shutil.copytree(kit / pieza, destino / "specfounder" / pieza, dirs_exist_ok=True)
    shutil.copy(kit / "RENDIMIENTO.md", destino / "specfounder" / "RENDIMIENTO.md")
    escritos.append("specfounder/")

    # 4c. Guía de usuario: la /ayuda la lee relativa al paquete (../AYUDA.md)
    shutil.copy(RAIZ / "AYUDA.md", destino / "AYUDA.md")
    escritos.append("AYUDA.md")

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
    for s in ("validar_spec.py", "validar_preparacion.py", "tareas.py", "plan.py",
              "clasificar_riesgo.py", "capacidad.py", "tablero.py", "medir_sesiones.py", "rutas-sensibles.conf"):
        shutil.copy(RAIZ / "scripts" / s, destino / "scripts" / s)
        escritos.append(f"scripts/{s}")
    return escritos


def arbol(p: Path) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for f in sorted(p.rglob("*")):
        if f.is_file():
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
        assert len(list((destino / "agents").glob("*.md"))) == 10
        assert (destino / "skills" / "sf-implementar" / "SKILL.md").is_file()
        hooks = json.loads((destino / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        assert set(hooks["hooks"]) == set(EVENTOS_TABLERO)
        assert "${CLAUDE_PLUGIN_ROOT}" in hooks["hooks"]["Stop"][0]["hooks"][0]["command"]
        assert (destino / "scripts" / "tareas.py").is_file()
        assert (destino / "AYUDA.md").is_file()
        # determinismo: dos construcciones son idénticas
        with tempfile.TemporaryDirectory() as d2:
            otro = Path(d2) / "plugin"
            construir(otro)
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
    print(f"✓ plugin/ generado ({len(escritos)} entradas, versión {version()}).")
    print("  Instálalo con: claude plugin install desde este repo, o añádelo a tu marketplace.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
