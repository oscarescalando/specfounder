#!/usr/bin/env python3
"""plan.py — planes cortos por fases (carril de sf-plan-corto), sin modelo.

Uso:
  plan.py lista [RUTA]        pasos del plan con su fase y estado
  plan.py siguiente [RUTA]    el paso que toca: primer `- [ ]` de la primera fase inconclusa
  plan.py estado [RUTA]       avance por fase (hechos/total)
  plan.py validar [RUTA]      forma del plan: nada sin leer, ≥ 1 fase, ≥ 1 paso, sin fase vacía
  plan.py --self-test

Formato (sf-plan-corto): `## Fase 1 — <corte vertical que funciona solo>` con pasos `- [ ] …`.
Vale cualquier viñeta (`-`, `*`, `+` o `1.`), con sangrado, y `[x]` o `[X]`. Una casilla que no se puede leer, o que
está antes de la primera fase, es FAIL en `validar` y un aviso en las demás órdenes.
Busca el plan en ./docs/planes/*/plan.md, ./plan.md o ./PLAN.md (el más reciente con pasos).

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tareas import CASILLA, FASE, buscar_tasks, citar, fases_sin_leer, visibles  # noqa: E402

PASO = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[([ xX])\]\s+(.+)$")


def buscar_plan(ruta: Path) -> Path | None:
    candidatos = sorted((ruta / "docs" / "planes").glob("*/plan.md")) if (ruta / "docs" / "planes").is_dir() else []
    candidatos = sorted(candidatos, key=lambda p: p.stat().st_mtime, reverse=True)
    candidatos += [p for p in (ruta / "plan.md", ruta / "PLAN.md") if p.is_file()]
    return next((p for p in candidatos if any(CASILLA.match(ln) for _, ln in visibles(p.read_text(encoding="utf-8")))), None)


def fases(texto: str) -> list[dict]:
    """[{nombre, pasos: [(hecha, texto, n_linea)]}]"""
    salida, actual = [], None
    for n, ln in visibles(texto):
        if FASE.match(ln):
            actual = {"nombre": ln.lstrip("# ").strip(), "pasos": []}
            salida.append(actual)
            continue
        m = PASO.match(ln)
        if m and actual is not None:
            actual["pasos"].append((m.group(1) != " ", m.group(2).strip(), n))
    return salida


def sin_leer(texto: str) -> list[tuple[int, str]]:
    """(línea, texto) de las casillas que `fases()` no ve: mal escritas o antes de la primera fase."""
    leidos = {n for f in fases(texto) for _, _, n in f["pasos"]}
    return [(n, ln.strip()) for n, ln in visibles(texto) if CASILLA.match(ln) and n not in leidos]


def validar_forma(texto: str) -> list[tuple[bool, str]]:
    fs = fases(texto)
    vacias = [f["nombre"] for f in fs if not f["pasos"]]
    total = sum(len(f["pasos"]) for f in fs)
    ilegibles, fases_mal = sin_leer(texto), fases_sin_leer(texto)
    return [
        (bool(fs) and not fases_mal, f"hay fases «## Fase n — nombre» (encontradas {len(fs)}; mal escritas: {citar(fases_mal)})"),
        (not ilegibles, f"todo paso se lee: «- [ ] paso» debajo de su fase (sin leer: {citar(ilegibles)})"),
        (total >= 1, f"hay pasos (encontrados {total})"),
        (not vacias, f"ninguna fase vacía (vacías: {', '.join(vacias) or 'ninguna'})"),
    ]


def siguiente(fs: list[dict]) -> str:
    for f in fs:
        for hecha, texto, _ in f["pasos"]:
            if not hecha:
                return f"FASE: {f['nombre']}\nPASO: {texto}"
    return "plan completo — todas las fases están hechas"


def estado(fs: list[dict]) -> str:
    lineas = [f"| Fase | Avance |", "|---|---|"]
    for f in fs:
        hechos = sum(1 for h, _, _ in f["pasos"] if h)
        marca = "✅" if hechos == len(f["pasos"]) else ("▶️" if any(not h for h, _, _ in f["pasos"]) else "⬜")
        lineas.append(f"| {marca} {f['nombre']} | {hechos}/{len(f['pasos'])} |")
    return "\n".join(lineas)


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    texto = """# Plan — exportar CSV

Añade exportación de reportes.

## Fase 1 — endpoint que funciona solo
- [ ] endpoint /reportes.csv con el caso feliz
- [ ] error path sin datos

## Fase 2 — botón en la interfaz
- [x] botón con estado de carga
"""
    fs = fases(texto)
    assert len(fs) == 2 and len(fs[0]["pasos"]) == 2, fs
    assert fs[1]["pasos"][0][0] is True, fs[1]
    ok = validar_forma(texto)
    assert all(g for g, _ in ok), [m for g, m in ok if not g]
    assert "FASE: Fase 1" in siguiente(fs) and "endpoint /reportes.csv" in siguiente(fs)
    vacio = "# Plan\n\n## Fase 1 — sin pasos\n"
    fallos = " | ".join(m for g, m in validar_forma(vacio) if not g)
    assert "ninguna fase vacía" in fallos, fallos
    assert "plan completo" in siguiente(fases("# x\n\n## Fase 1 — a\n- [x] único\n"))
    # Las variantes de Markdown se leen igual; lo que no se puede leer se nombra, no se pierde.
    igual = texto.replace("- [ ] error", "  * [ ] error").replace("- [x] botón", "1. [X] botón") + "<!--\n- [ ] ejemplo\n-->\n"
    assert fases(igual) == fs and not sin_leer(igual) and all(g for g, _ in validar_forma(igual)), fases(igual)
    for mala in ("- [] error path", "- [ ]error path", "-[ ] error path", "- [✓] error path"):
        malo = texto.replace("- [ ] error path sin datos", mala)
        assert sin_leer(malo) == [(7, mala)] and f"línea 7: «{mala}»" in " | ".join(m for g, m in validar_forma(malo) if not g), mala
    antes = texto.replace("## Fase 1", "- [ ] preparar datos\n\n## Fase 1")
    assert "línea 5: «- [ ] preparar datos»" in " | ".join(m for g, m in validar_forma(antes) if not g)
    assert "mal escritas: línea 9: «### Fase 2" in " | ".join(m for g, m in validar_forma(texto.replace("## Fase 2", "### Fase 2")) if not g)
    tabla = estado(fs)
    assert "0/2" in tabla and "✅" in tabla and "▶️" in tabla, tabla
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "docs" / "planes" / "viejo").mkdir(parents=True)
        (r / "docs" / "planes" / "viejo" / "plan.md").write_text(vacio, encoding="utf-8")
        (r / "plan.md").write_text(texto, encoding="utf-8")
        assert buscar_plan(r) == r / "plan.md"

        def correr(orden: str, contenido: str) -> tuple[int, str]:
            (r / "plan.md").write_text(contenido, encoding="utf-8")
            s = io.StringIO()
            with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
                codigo = main(["plan.py", orden, d])
            return codigo, s.getvalue()

        # Con un paso sin leer se puede seguir, avisando; lo que no se puede es dar el plan por completo.
        for contenido, codigo, dice in (("## Fase 1 — a\n- [x] uno\n", 0, "plan completo"), ("- [ ] sin fase\n", 1, "línea 1: «- [ ] sin fase»"),
                                        ("## Fase 1 — a\n- [x] uno\n- [] dos\n", 1, "línea 3: «- [] dos»"),
                                        ("## Fase 1 — a\n- [ ] uno\n- [] dos\n", 0, "Aviso: en el plan hay pasos que no se leen: línea 3")):
            cod, dicho = correr("siguiente", contenido)
            assert cod == codigo and dice in dicho and (codigo == 0 or "completo" not in dicho), (contenido, cod, dicho)
        assert correr("validar", "## Fase 1 — a\n- [x] uno\n- [] dos\n")[0] == 1 and correr("estado", texto)[0] == 0
        # El plan de un spec no lleva pasos: los lleva TASKS.md, y se dice con qué se comprueba
        sin_tareas = correr("validar", "# Plan\n\n- Fase 1: base\n")
        (r / "TASKS.md").write_text("- [ ] TG-1 · x\n", encoding="utf-8")
        con_tareas = correr("validar", "# Plan\n\n- Fase 1: base\n")
        assert sin_tareas[0] == con_tareas[0] == 1 and "TASKS.md" not in sin_tareas[1] and "validar_preparacion.py" in con_tareas[1], (sin_tareas, con_tareas)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args:
        print(__doc__)
        return 2
    cmd = args[0]
    ruta = Path(args[1] if len(args) > 1 else ".").expanduser().resolve()
    f = buscar_plan(ruta)
    if not f:
        print("✗ no encontré un plan con pasos (busqué ./docs/planes/*/plan.md, ./plan.md, ./PLAN.md)", file=sys.stderr)
        if buscar_tasks(ruta):
            print("  Esto es para planes cortos. Este proyecto tiene TASKS.md: compruébalo con validar_preparacion.py y avanza con tareas.py", file=sys.stderr)
        return 1
    texto = f.read_text(encoding="utf-8")
    fs = fases(texto)
    if cmd == "validar":
        resultados = validar_forma(texto)
        fallos = [m for ok, m in resultados if not ok]
        for m in fallos:
            print(f"✗ {m}")
        print(f"FAIL: plan ({len(fallos)} en rojo)" if fallos else f"PASS: plan ({len(resultados)} comprobaciones)")
        return 1 if fallos else 0
    ilegibles = sin_leer(texto)
    if ilegibles:
        cierra = cmd == "siguiente" and all(hecha for fase in fs for hecha, _, _ in fase["pasos"])  # diría «plan completo»
        print(f"{'✗' if cierra else 'Aviso:'} en el plan hay pasos que no se leen: {citar(ilegibles)}. "
              "Escríbelos como «- [ ] paso» debajo de su fase y comprueba con plan.py validar", file=sys.stderr)
        if cierra:
            return 1
    if cmd == "lista":
        print(f"Plan: {f}")
        for fase in fs:
            for hecha, texto_paso, _ in fase["pasos"]:
                print(f"- [{'x' if hecha else ' '}] {fase['nombre']} · {texto_paso}")
        return 0
    if cmd == "siguiente":
        print(siguiente(fs))
        return 0
    if cmd == "estado":
        print(estado(fs))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
