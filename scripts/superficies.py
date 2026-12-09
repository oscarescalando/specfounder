#!/usr/bin/env python3
"""superficies.py — SurfaceSpec: qué soporta cada IDE y qué degrada SpecFounder en él (0 tokens).

Principio FAIL-CLOSED: una capacidad que no está declarada en esta tabla NO existe —
el instalador y las skills no la asumen aunque el host "quizá" la tenga. Para añadir
un host o una capacidad, se declara aquí primero (una sola fuente de verdad).

Uso:
  superficies.py mostrar [IDE]    la tabla completa, o el detalle de un IDE
  superficies.py capaz IDE CAP    ¿soporta IDE esa capacidad? (exit 0 sí · 1 no · 2 desconocido)
  superficies.py degradar IDE     qué pierde ese IDE y qué hace SpecFounder en su lugar
  superficies.py tabla            la tabla en markdown (para SUPERFICIES.md, entre marcadores)
  superficies.py --json
  superficies.py --self-test

Capacidades consultables: subagentes · skills · comandos · hooks · regla · presupuesto_kb · instalador.
Exit 0 bien · 1 no-soporta · 2 IDE/capacidad desconocida.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CAPACIDADES = ("subagentes", "skills", "comandos", "hooks", "regla", "presupuesto_kb", "instalador")

# La tabla: una sola fuente de verdad. Fail-closed: lo que falta aquí = False.
SUPERFICIES: dict[str, dict] = {
    "claude-code": {
        "subagentes": True,  # frontmatter con model, tools, maxTurns
        "skills": True,      # .claude/skills/<nombre>/SKILL.md
        "comandos": {"dir": ".claude/commands", "en_proyecto": True},
        "hooks": ["SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "SubagentStop", "Stop"],
        "regla": None,       # no necesita regla siempre-on: skills + agentes + comandos
        "presupuesto_kb": 9.5,
        "instalador": "scripts/install-claude-code.sh",
        "nota": "Host de referencia: el único con el ciclo completo (sub-agentes, hooks del tablero, doble barrera).",
    },
    "opencode": {
        "subagentes": "simple",  # agentes markdown sin model/tools/maxTurns garantizados
        "skills": False,         # no carga SKILL.md; los procedimientos van referenciados
        "comandos": {"dir": ".opencode/command", "en_proyecto": True},
        "hooks": [],
        "regla": "AGENTS.md",
        "presupuesto_kb": 4.0,
        "instalador": "scripts/instalar.py opencode <proyecto>",
        "nota": "Comandos + monolito en AGENTS.md bajo demanda. Skills degradan a referencias del coordinator.",
    },
    "codex": {
        "subagentes": False,
        "skills": False,
        "comandos": {"dir": "~/.codex/prompts", "en_proyecto": False},  # VSCode+Copilot: .github/prompts/
        "hooks": [],
        "regla": "AGENTS.md",
        "presupuesto_kb": 4.0,
        "instalador": "scripts/instalar.py codex <proyecto>",
        "nota": "AGENTS.md + cargadores globales. Sin hooks ni sub-agentes: gates por CLI en el terminal.",
    },
    "cursor": {
        "subagentes": False,
        "skills": False,
        "comandos": {"dir": ".cursor/commands", "en_proyecto": True},
        "hooks": [],
        "regla": ".cursor/rules/specfounder-v2.mdc",
        "presupuesto_kb": 4.0,
        "instalador": "scripts/instalar.py cursor <proyecto>",
        "nota": "Monolito como Project Rule (siempre-on: su peso cuenta el presupuesto del host). Requiere modo Agent.",
    },
    "antigravity": {
        "subagentes": False,
        "skills": False,
        "comandos": None,  # sin mecanismo de comandos declarado → no se instalan
        "hooks": [],
        "regla": "AGENTS.md",
        "presupuesto_kb": 4.0,
        "instalador": "scripts/instalar.py antigravity <proyecto>",
        "nota": "Solo regla (AGENTS.md) + gates por CLI. El mecanismo exacto de reglas puede cambiar: verificar contra tu versión.",
    },
}


def capaz(ide: str, cap: str) -> bool:
    """Fail-closed: IDE o capacidad desconocida → False (y el CLI lo distingue con exit 2)."""
    h = SUPERFICIES.get(ide)
    if not h or cap not in CAPACIDADES:
        return False
    v = h[cap]
    return bool(v)


def degradaciones(ide: str) -> list[str]:
    """Qué pierde este IDE respecto a claude-code y qué hace SpecFounder en su lugar."""
    h = SUPERFICIES.get(ide)
    if not h:
        raise SystemExit(f"IDE desconocido: {ide} (conocidos: {', '.join(SUPERFICIES)})")
    fuera = []
    if h["subagentes"] is not True:
        fuera.append("sub-agentes con contexto aislado → la exploración corre por etapas en el hilo (el monolito ya lo define así)")
    if not h["skills"]:
        fuera.append("skills sf-* como carga bajo demanda → los procedimientos viven en el coordinator/monolito; el detalle en specfounder-v2/skills/")
    if not h["hooks"]:
        fuera.append("hooks (tablero vivo + doble barrera) → corre los gates a mano: python3 .claude/specfounder/scripts/*.py")
    if h["comandos"] is None:
        fuera.append("comandos /iniciar /retomar /ayuda → pide «Crea el spec de este proyecto con SpecFounder v2»")
    if not fuera:
        fuera.append("(sin degradaciones)")
    return fuera


def tabla_md() -> str:
    lineas = [
        "| IDE | Sub-agentes | Skills | Comandos | Hooks | Regla siempre-on | Presupuesto | Instalador |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for ide, h in SUPERFICIES.items():
        sub = {True: "✓ model/tools/maxTurns", "simple": "△ markdown simple", False: "✗"}[h["subagentes"]]
        cmd = h["comandos"]["dir"] if h["comandos"] else "✗"
        hooks = f"{len(h['hooks'])} eventos" if h["hooks"] else "✗"
        regla = h["regla"] or "—"
        lineas.append(f"| {ide} | {sub} | {'✓' if h['skills'] else '✗'} | `{cmd}` | {hooks} | `{regla}` | {h['presupuesto_kb']} KB | `{h['instalador']}` |")
    return "\n".join(lineas)


def self_test() -> int:
    assert set(SUPERFICIES) >= {"claude-code", "opencode", "codex", "cursor", "antigravity"}
    ref = SUPERFICIES["claude-code"]
    assert ref["subagentes"] is True and ref["skills"] and ref["hooks"], "claude-code es el host de referencia"
    assert capaz("claude-code", "hooks") and not capaz("codex", "hooks")
    assert capaz("cursor", "comandos") and not capaz("antigravity", "comandos")
    assert capaz("codex", "regla") == "AGENTS.md" or SUPERFICIES["codex"]["regla"] == "AGENTS.md"
    assert not capaz("no-existe", "hooks") and not capaz("codex", "cap-inventada")
    for ide, h in SUPERFICIES.items():
        assert h["presupuesto_kb"] > 0 and h["instalador"], ide
        assert Path(h["instalador"].split()[0]).is_file() or ide != "claude-code", ide  # el de claude-code existe
        assert isinstance(degradaciones(ide), list)
    d = degradaciones("antigravity")
    assert any("comandos" in x for x in d) and any("hooks" in x for x in d)
    t = tabla_md()
    assert "| IDE |" in t and "antigravity" in t
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    json_out = "--json" in args
    args = [a for a in args if a != "--json"]
    if "--self-test" in args:
        return self_test()
    if not args:
        print(__doc__)
        return 2
    cmd = args[0]
    if cmd == "mostrar":
        ide = args[1] if len(args) > 1 else None
        if ide:
            h = SUPERFICIES.get(ide)
            if not h:
                print(f"✗ IDE desconocido: {ide}", file=sys.stderr)
                return 2
            if json_out:
                print(json.dumps({ide: h}, ensure_ascii=False, indent=2))
            else:
                print(f"{ide}:\n" + "\n".join(f"  {k}: {v}" for k, v in h.items()))
            return 0
        if json_out:
            print(json.dumps(SUPERFICIES, ensure_ascii=False, indent=2))
        else:
            print(tabla_md())
        return 0
    if cmd == "capaz":
        if len(args) < 3:
            print(__doc__)
            return 2
        ide, cap = args[1], args[2]
        if ide not in SUPERFICIES or cap not in CAPACIDADES:
            print(f"✗ desconocido: {'' if ide in SUPERFICIES else 'IDE '}{ide}{'' if cap in CAPACIDADES else ' / capacidad ' + cap}",
                  file=sys.stderr)
            return 2
        ok = capaz(ide, cap)
        print(f"{'✓' if ok else '✗'} {ide} · {cap}: {SUPERFICIES[ide][cap]}")
        return 0 if ok else 1
    if cmd == "degradar":
        if len(args) < 2:
            print(__doc__)
            return 2
        for x in degradaciones(args[1]):
            print(f"- {x}")
        return 0
    if cmd == "tabla":
        print(tabla_md())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
