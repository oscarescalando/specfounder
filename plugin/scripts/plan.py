#!/usr/bin/env python3
"""plan.py — planes cortos por fases (carril de sf-plan-corto), sin modelo.

Uso:
  plan.py lista [RUTA]        pasos del plan con su fase y estado
  plan.py siguiente [RUTA]    el paso que toca: primer `- [ ]` de la primera fase inconclusa
  plan.py estado [RUTA]       avance por fase (hechos/total)
  plan.py validar [RUTA]      forma del plan: ≥ 1 fase, ≥ 1 paso, sin fase vacía
  plan.py --self-test

Formato (sf-plan-corto): `## Fase 1 — <corte vertical que funciona solo>` con pasos `- [ ] …`.
Buscar el plan en ./docs/planes/*/plan.md, ./plan.md o ./PLAN.md (el más reciente con pasos).

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PASO = re.compile(r"^-\s+\[( |x)\]\s+(.+)$", flags=re.MULTILINE)


def buscar_plan(ruta: Path) -> Path | None:
    candidatos = sorted((ruta / "docs" / "planes").glob("*/plan.md")) if (ruta / "docs" / "planes").is_dir() else []
    candidatos = sorted(candidatos, key=lambda p: p.stat().st_mtime, reverse=True)
    candidatos += [p for p in (ruta / "plan.md", ruta / "PLAN.md") if p.is_file()]
    return next((p for p in candidatos if PASO.search(p.read_text(encoding="utf-8"))), None)


def fases(texto: str) -> list[dict]:
    """[{nombre, pasos: [(hecha, texto, n_linea)]}]"""
    salida, actual = [], None
    for n, ln in enumerate(texto.splitlines(), 1):
        if re.match(r"^##\s+Fase\b", ln):
            actual = {"nombre": ln.lstrip("# ").strip(), "pasos": []}
            salida.append(actual)
            continue
        m = PASO.match(ln)
        if m and actual is not None:
            actual["pasos"].append((m.group(1) == "x", m.group(2).strip(), n))
    return salida


def validar_forma(texto: str) -> list[tuple[bool, str]]:
    fs = fases(texto)
    vacias = [f["nombre"] for f in fs if not f["pasos"]]
    total = sum(len(f["pasos"]) for f in fs)
    return [
        (bool(fs), f"hay fases (encontradas {len(fs)})"),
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
    tabla = estado(fs)
    assert "0/2" in tabla and "✅" in tabla and "▶️" in tabla, tabla
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "docs" / "planes" / "viejo").mkdir(parents=True)
        (r / "docs" / "planes" / "viejo" / "plan.md").write_text(vacio, encoding="utf-8")
        (r / "plan.md").write_text(texto, encoding="utf-8")
        assert buscar_plan(r) == r / "plan.md"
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
