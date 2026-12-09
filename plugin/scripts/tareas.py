#!/usr/bin/env python3
"""tareas.py — cola de tareas sobre TASKS.md (formato definido por la skill sf-plan), sin modelo.

Uso:
  tareas.py lista [RUTA]          tabla de tareas con estado y fase
  tareas.py siguiente [TG-n]      paquete de la tarea: línea + trazabilidad + dónde está en el SPEC
  tareas.py hecha TG-n            marca la tarea como hecha (edición mínima: [ ] → [x])
  tareas.py validar [RUTA]        forma del TASKS.md: ids únicos, trazabilidad, ≥ 1 fase
  tareas.py --self-test

Formato de línea (sf-plan): `- [ ] TG-1 · texto · cubre S3.Módulo-X · prueba: SC-1`
Fases: `## Fase 1 — nombre (P1)`.

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

LINEA = re.compile(r"^-\s+\[( |x)\]\s+(TG-\d+)\s+·\s+(.+?)$", flags=re.MULTILINE)


def buscar_tasks(ruta: Path) -> Path | None:
    candidatos = [ruta / "TASKS.md", ruta / "docs" / "TASKS.md", ruta / ".specfounder" / "TASKS.md"]
    return next((c for c in candidatos if c.is_file()), None)


def cargar(ruta: Path) -> tuple[str, Path | None]:
    f = buscar_tasks(ruta)
    return (f.read_text(encoding="utf-8"), f) if f else ("", None)


def tareas(texto: str) -> list[dict]:
    """[{id, hecha, texto, cubre, prueba, fase, linea}] en orden."""
    salida, fase = [], "(sin fase)"
    for n, ln in enumerate(texto.splitlines(), 1):
        if re.match(r"^##\s+Fase\b", ln):
            fase = ln.lstrip("# ").strip()
            continue
        m = LINEA.match(ln)
        if m:
            hecha, ident, resto = m.group(1) == "x", m.group(2), m.group(3)
            cubre = re.search(r"·\s*cubre\s+([^·]+?)(?:\s*·|$)", resto)
            prueba = re.search(r"·\s*prueba:\s*([^·]+)$", resto)
            salida.append({"id": ident, "hecha": hecha, "texto": resto.strip(), "fase": fase, "linea": n,
                           "cubre": cubre.group(1).strip() if cubre else "",
                           "prueba": prueba.group(1).strip() if prueba else ""})
    return salida


def validar_forma(texto: str) -> list[tuple[bool, str]]:
    ts = tareas(texto)
    ids = [t["id"] for t in ts]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    sin_traza = [t["id"] for t in ts if not t["cubre"]]
    fases = len(re.findall(r"^##\s+Fase\b", texto, flags=re.MULTILINE))
    r = [
        (bool(ts), f"hay tareas TG-n (encontradas {len(ts)})"),
        (not dup, f"ids TG-n únicos (duplicados: {', '.join(dup) or 'ninguno'})"),
        (not sin_traza, f"toda tarea declara «· cubre …» (sin trazabilidad: {', '.join(sin_traza[:4]) or 'ninguna'})"),
        (fases >= 1, f"hay fases (encontradas {fases})"),
    ]
    return r


def paquete(ts: list[dict], ident: str | None) -> str:
    elegida = None
    if ident:
        elegida = next((t for t in ts if t["id"] == ident), None)
        if not elegida:
            return f"no existe {ident} en TASKS.md"
    else:
        elegida = next((t for t in ts if not t["hecha"]), None)
        if not elegida:
            return "no hay tareas pendientes — TASKS.md completo"
    s = [f"PAQUETE {elegida['id']} · {elegida['fase']}",
         f"- Tarea: {elegida['texto'].split('·')[0].strip()}",
         f"- Trazabilidad: cubre {elegida['cubre'] or 'NO DECLARADA'}"]
    if elegida["prueba"]:
        s.append(f"- Prueba esperada: {elegida['prueba']}")
    s.append("- Lee del SPEC/PLAN las secciones citadas antes de escribir código; los términos del glosario (CONTEXT) son los únicos válidos.")
    pendientes = sum(1 for t in ts if not t["hecha"])
    s.append(f"- Pendientes en TASKS.md: {pendientes} de {len(ts)}")
    return "\n".join(s)


def marcar(texto: str, f: Path, ident: str) -> int:
    nuevo, n = re.subn(rf"^-\s+\[ \]\s+({ident})\s+·", rf"- [x] \1 ·", texto, count=1, flags=re.MULTILINE)
    if n == 0:
        print(f"✗ no hay tarea pendiente {ident}", file=sys.stderr)
        return 1
    f.write_text(nuevo, encoding="utf-8")
    print(f"{ident} marcada como hecha")
    return 0


def self_test() -> int:
    import tempfile
    texto = """# TASKS — demo

## Fase 1 — MVP (P1)

- [ ] TG-1 · registrar gasto con monto y fecha · cubre S3.Módulo-Gastos · prueba: SC-1
- [ ] TG-2 · calcular saldo del grupo · cubre S3.Módulo-Saldo
- [x] TG-3 · login de usuario · cubre S2.Usuarios

## Fase 2 — Extras (P2)

- [ ] TG-4 · exportar a CSV · cubre S3.Módulo-Reportes
"""
    ts = tareas(texto)
    assert len(ts) == 4 and ts[0]["id"] == "TG-1" and ts[2]["hecha"], ts
    assert ts[0]["cubre"] == "S3.Módulo-Gastos" and ts[0]["prueba"] == "SC-1", ts[0]
    assert "Fase 2" in ts[3]["fase"], ts[3]
    ok = validar_forma(texto)
    assert all(g for g, _ in ok), [m for g, m in ok if not g]
    roto = texto.replace("· cubre S3.Módulo-Saldo", "").replace("TG-4", "TG-2")
    fallos = " | ".join(m for g, m in validar_forma(roto) if not g)
    for esperado in ("duplicados: TG-2", "sin trazabilidad: TG-2"):
        assert esperado in fallos, (esperado, fallos)
    paq = paquete(ts, None)
    for esperado in ("PAQUETE TG-1", "cubre S3.Módulo-Gastos", "Pendientes en TASKS.md: 3 de 4"):
        assert esperado in paq, (esperado, paq)
    assert "no existe TG-9" in paquete(ts, "TG-9")
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "TASKS.md"
        f.write_text(texto, encoding="utf-8")
        assert marcar(texto, f, "TG-1") == 0
        nuevo = f.read_text(encoding="utf-8")
        assert "- [x] TG-1" in nuevo and "- [ ] TG-2" in nuevo
        assert marcar(nuevo, f, "TG-1") == 1  # ya estaba hecha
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
    texto, f = cargar(ruta)
    if cmd in ("lista", "siguiente", "validar") and not texto:
        print("✗ no encontré TASKS.md (busqué en ./, ./docs/, .specfounder/)", file=sys.stderr)
        return 1
    if cmd == "validar":
        resultados = validar_forma(texto)
        fallos = [m for ok, m in resultados if not ok]
        for m in fallos:
            print(f"✗ {m}")
        print(f"FAIL: TASKS.md ({len(fallos)} en rojo)" if fallos else f"PASS: TASKS.md ({len(resultados)} comprobaciones)")
        return 1 if fallos else 0
    ts = tareas(texto)
    if cmd == "lista":
        print("| Tarea | Estado | Fase | Cubre |", "|---|---|---|---|")
        for t in ts:
            print(f"| {t['id']} | {'[x]' if t['hecha'] else '[ ]'} | {t['fase']} | {t['cubre'] or '—'} |")
        return 0
    if cmd == "siguiente":
        print(paquete(ts, args[2] if len(args) > 2 else None))
        return 0
    if cmd == "hecha":
        if len(args) < 2:
            print("uso: tareas.py hecha TG-n", file=sys.stderr)
            return 2
        return marcar(texto, f, args[1]) if f else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
