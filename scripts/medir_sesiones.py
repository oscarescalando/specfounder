#!/usr/bin/env python3
"""medir_sesiones.py — costo en tokens de las sesiones de Claude Code de un proyecto.

Lee las transcripciones locales (~/.claude/projects/<proyecto>/*.jsonl) y resume, por
sesión, cuánto contexto se pagó y dónde. Sirve para comparar una versión del kit contra
la anterior con datos y no con impresiones. Solo lectura; no envía nada a ningún sitio.

Uso:
  medir_sesiones.py [RUTA_PROYECTO]     por defecto, el directorio actual
  medir_sesiones.py --dir CARPETA       carpeta de transcripciones ya resuelta
  medir_sesiones.py --self-test

Opciones:
  --agentes        tabla de sub-agentes por tipo: cuántos, turnos y tokens por agente, modelo real
  --por-skill      desglosa cada sesión por fase: desde que se invoca un skill hasta el siguiente
  --umbral N       contexto, en miles de tokens, a partir del cual un turno cuenta como saturado (150)
  --json           salida en JSON

Columnas:
  entrada   tokens de entrada sumados en todos los turnos (nuevos + caché leída + caché escrita)
  salida    tokens generados
  pico      mayor contexto de un solo turno
  saturados turnos con contexto por encima del umbral, sobre el total
  subag.    llamadas a sub-agentes y sus tokens de entrada
  edic.     Edit/Write hechos por el hilo principal (trabajo que no se delegó)
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERRAMIENTAS_AGENTE = {"Agent", "Task"}
HERRAMIENTAS_EDICION = {"Edit", "Write", "NotebookEdit", "MultiEdit"}


def mensajes(ruta: Path):
    """Un registro por respuesta del modelo. Varias líneas comparten id: se queda el mayor uso."""
    vistos: dict[str, dict] = {}
    orden: list[str] = []
    try:
        lineas = ruta.open(encoding="utf-8", errors="replace")
    except OSError:
        return []
    with lineas:
        for n, linea in enumerate(lineas):
            if '"assistant"' not in linea:
                continue
            try:
                d = json.loads(linea)
            except ValueError:
                continue
            msg = d.get("message")
            if d.get("type") != "assistant" or not isinstance(msg, dict):
                continue
            uso = msg.get("usage") or {}
            ident = msg.get("id") or f"linea-{n}"
            ctx = sum(int(uso.get(k) or 0) for k in
                      ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            reg = vistos.get(ident)
            if reg is None:
                reg = vistos[ident] = {"ctx": 0, "salida": 0, "herramientas": [], "skill": "",
                                       "ts": d.get("timestamp", ""), "modelo": msg.get("model", "")}
                orden.append(ident)
            reg["ctx"] = max(reg["ctx"], ctx)
            reg["leida"] = max(reg.get("leida", 0), int(uso.get("cache_read_input_tokens") or 0))
            reg["salida"] = max(reg["salida"], int(uso.get("output_tokens") or 0))
            reg["skill"] = d.get("attributionSkill") or reg["skill"]
            for bloque in msg.get("content") or []:
                if isinstance(bloque, dict) and bloque.get("type") == "tool_use":
                    reg["herramientas"].append(bloque.get("name", ""))
    return [vistos[i] for i in orden]


def acumular(regs, umbral: int) -> dict:
    a = {"turnos": len(regs), "leida": sum(r.get("leida", 0) for r in regs), "entrada": 0, "salida": 0, "pico": 0, "saturados": 0, "agentes": 0, "ediciones": 0}
    for r in regs:
        a["entrada"] += r["ctx"]
        a["salida"] += r["salida"]
        a["pico"] = max(a["pico"], r["ctx"])
        a["saturados"] += r["ctx"] > umbral
        a["agentes"] += sum(h in HERRAMIENTAS_AGENTE for h in r["herramientas"])
        a["ediciones"] += sum(h in HERRAMIENTAS_EDICION for h in r["herramientas"])
    return a


def medir(carpeta: Path, umbral: int) -> list[dict]:
    sesiones = []
    for f in sorted(carpeta.glob("*.jsonl"), key=lambda p: p.stat().st_mtime):
        regs = mensajes(f)
        if not regs:
            continue
        s = acumular(regs, umbral)
        fechas = sorted(r["ts"][:10] for r in regs if r["ts"])
        sub = [m for g in sorted((carpeta / f.stem / "subagents").glob("*.jsonl")) for m in mensajes(g)]
        # Fase = último skill invocado; se arrastra hasta que se invoca otro.
        por_skill: dict[str, list] = defaultdict(list)
        fase = "(antes del primer skill)"
        for r in regs:
            fase = r["skill"] or fase
            por_skill[fase].append(r)
        s.update(
            sesion=f.stem[:8],
            desde=fechas[0] if fechas else "",
            hasta=fechas[-1] if fechas else "",
            modelo=max({r["modelo"] for r in regs if r["modelo"]} or {""}, key=lambda m: sum(r["modelo"] == m for r in regs)),
            sub_entrada=sum(m["ctx"] for m in sub),
            sub_salida=sum(m["salida"] for m in sub),
            por_skill={k: acumular(v, umbral) for k, v in por_skill.items()},
        )
        sesiones.append(s)
    return sesiones


def medir_agentes(carpeta: Path) -> str:
    """Sub-agentes agrupados por tipo. El costo de un agente crece con el cuadrado de sus turnos."""
    tipos: dict[str, dict] = defaultdict(lambda: {"n": 0, "turnos": 0, "entrada": 0, "max": 0, "modelos": defaultdict(int)})
    for f in carpeta.glob("*/subagents/*.jsonl"):
        regs = mensajes(f)
        if not regs:
            continue
        tipo = "?"
        try:
            tipo = json.loads(f.with_name(f.stem + ".meta.json").read_text(encoding="utf-8")).get("agentType") or "?"
        except (OSError, ValueError):
            pass
        entrada = sum(r["ctx"] for r in regs)
        a = tipos[tipo]
        a["n"] += 1
        a["turnos"] += len(regs)
        a["entrada"] += entrada
        a["max"] = max(a["max"], entrada)
        a["modelos"][regs[0]["modelo"] or "?"] += 1
    s = ["| Tipo de agente | Agentes | Turnos/agente | Entrada total | Por agente | El más caro | Modelo real |",
         "|---|---|---|---|---|---|---|"]
    for tipo, a in sorted(tipos.items(), key=lambda kv: -kv[1]["entrada"]):
        modelos = ", ".join(f"{m} ×{c}" for m, c in sorted(a["modelos"].items(), key=lambda kv: -kv[1]))
        s.append(f"| {tipo} | {a['n']} | {a['turnos'] // a['n']} | {n(a['entrada'])} | {n(a['entrada'] // a['n'])} "
                 f"| {n(a['max'])} | {modelos} |")
    return "\n".join(s)


def n(valor: int) -> str:
    if valor >= 1_000_000:
        return f"{valor / 1_000_000:.1f}M"
    if valor >= 1_000:
        return f"{valor / 1_000:.0f}k"
    return str(valor)


def informe(sesiones: list[dict], por_skill: bool, umbral: int) -> str:
    s = [f"| Sesión | Fechas | Modelo | Entrada | Salida | Pico | Saturados (>{umbral // 1000}k) | Subag. | Edic. |",
         "|---|---|---|---|---|---|---|---|---|"]
    for x in sesiones:
        fechas = x["desde"] if x["desde"] == x["hasta"] else f"{x['desde']} → {x['hasta']}"
        s.append(f"| {x['sesion']} | {fechas} | {x['modelo']} | {n(x['entrada'])} | {n(x['salida'])} | {n(x['pico'])} "
                 f"| {x['saturados']}/{x['turnos']} | {x['agentes']} · {n(x['sub_entrada'])} | {x['ediciones']} |")
        if por_skill:
            for skill, a in x["por_skill"].items():
                s.append(f"| ↳ desde {skill} | | | {n(a['entrada'])} | {n(a['salida'])} | {n(a['pico'])} "
                         f"| {a['saturados']}/{a['turnos']} | {a['agentes']} | {a['ediciones']} |")
    leida = sum(x.get("leida", 0) for x in sesiones)
    total = sum(x["entrada"] + x["sub_entrada"] for x in sesiones)
    saturada = sum(x["entrada"] for x in sesiones if x["turnos"] and x["saturados"] / x["turnos"] > 0.5)
    s.append("")
    s.append(f"Total de entrada (hilo + sub-agentes): {n(total)} en {len(sesiones)} sesiones. "
             f"{n(saturada)} corresponden a sesiones con más de la mitad de los turnos saturados. "
             f"Del hilo principal, {n(leida)} son relectura de contexto en caché.")
    return "\n".join(s)


def self_test() -> int:
    import tempfile

    def linea(ident, entrada, cache, salida, herramientas=(), skill=None, ts="2026-01-01T10:00:00Z"):
        d = {"type": "assistant", "timestamp": ts, "message": {
            "id": ident, "model": "m1",
            "usage": {"input_tokens": entrada, "cache_read_input_tokens": cache, "output_tokens": salida},
            "content": [{"type": "tool_use", "name": h} for h in herramientas]}}
        if skill:
            d["attributionSkill"] = skill
        return json.dumps(d)

    with tempfile.TemporaryDirectory() as d:
        carpeta = Path(d)
        (carpeta / "aaaaaaaa-1.jsonl").write_text("\n".join([
            '{"type":"user","message":{"content":"hola"}}',
            linea("m1", 1000, 9000, 100, skill="sfv-nuevo-proyecto"),
            linea("m1", 1000, 9000, 100, ["Edit"], skill="sfv-nuevo-proyecto"),   # misma respuesta, otra línea
            linea("m2", 2000, 198000, 50, ["Agent", "Write"], ts="2026-01-02T10:00:00Z"),
            "esto no es json",
        ]), encoding="utf-8")
        sub = carpeta / "aaaaaaaa-1" / "subagents"
        sub.mkdir(parents=True)
        (sub / "agent-x.jsonl").write_text(linea("s1", 500, 4500, 20), encoding="utf-8")
        (carpeta / "vacia.jsonl").write_text('{"type":"user"}\n', encoding="utf-8")

        res = medir(carpeta, 150_000)
        assert len(res) == 1, res
        x = res[0]
        assert (x["turnos"], x["entrada"], x["salida"], x["pico"]) == (2, 210_000, 150, 200_000), x
        assert (x["saturados"], x["agentes"], x["ediciones"]) == (1, 1, 2), x
        assert (x["sub_entrada"], x["sub_salida"]) == (5000, 20), x
        assert (x["desde"], x["hasta"]) == ("2026-01-01", "2026-01-02"), x
        assert x["por_skill"]["sfv-nuevo-proyecto"]["entrada"] == 210_000, x["por_skill"]
        assert x["por_skill"]["sfv-nuevo-proyecto"]["agentes"] == 1 and len(x["por_skill"]) == 1
        (sub / "agent-x.meta.json").write_text('{"agentType":"implementador"}', encoding="utf-8")
        tabla = medir_agentes(carpeta)
        assert "| implementador | 1 | 1 | 5k | 5k | 5k | m1 ×1 |" in tabla, tabla
        assert x["leida"] == 207_000, x["leida"]
        texto = informe(res, True, 150_000)
        assert "| aaaaaaaa |" in texto and "↳ desde sfv-nuevo-proyecto" in texto and "215k" in texto, texto
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if "-h" in args or "--help" in args:
        print(__doc__)
        return 0
    agentes = "--agentes" in args
    por_skill = "--por-skill" in args
    como_json = "--json" in args
    args = [a for a in args if a not in ("--por-skill", "--json", "--agentes")]
    umbral, carpeta = 150_000, None
    for opcion in ("--umbral", "--dir"):
        if opcion in args:
            i = args.index(opcion)
            if i + 1 >= len(args):
                print(__doc__, file=sys.stderr)
                return 2
            if opcion == "--umbral":
                umbral = int(args[i + 1]) * 1000
            else:
                carpeta = Path(args[i + 1]).expanduser()
            del args[i:i + 2]
    if carpeta is None:
        proyecto = Path(args[0] if args else ".").expanduser().resolve()
        carpeta = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(proyecto))
    if not carpeta.is_dir():
        print(f"no hay transcripciones en {carpeta}", file=sys.stderr)
        return 1
    if agentes:
        print(medir_agentes(carpeta))
        return 0
    sesiones = medir(carpeta, umbral)
    if not sesiones:
        print(f"sin sesiones con actividad en {carpeta}", file=sys.stderr)
        return 1
    print(json.dumps(sesiones, ensure_ascii=False, indent=1) if como_json else informe(sesiones, por_skill, umbral))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
