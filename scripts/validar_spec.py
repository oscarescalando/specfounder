#!/usr/bin/env python3
"""validar_spec.py — gate G1 de SpecFounder: valida la forma y completitud del spec neutral (sin modelo).

Uso:
  validar_spec.py [RUTA]              proyecto (<ruta>/.specfounder/SPEC.draft.md + CONTEXT.draft.md si existe)
                                      o carpeta de módulo (<ruta>/SPEC.draft.md, modo programa). Sin borrador,
                                      el spec ya emitido: <ruta>/SPEC.md + CONTEXT.md
  validar_spec.py --spec ARCHIVO      valida un archivo de spec concreto (p. ej. un SPEC.md ya emitido)
  validar_spec.py --self-test

Comprueba (checklist de sf-validate, versión determinista — el checklist deja de estar copiado en prosa):
  - sin placeholders `{{...}}` ni marcadores `TBD|por definir|pendiente de definir` (fuera de bloques de código)
  - las 6 secciones numeradas (`## 1.` … `## 6.`) presentes — los perfiles de dominio renombran etiquetas, no números
  - la Visión (sección 1) tiene máximo 2 párrafos
  - ≥ 2 criterios de éxito (SC-n)
  - fuera de alcance con ≥ 1 ítem
  - ≥ 1 módulo con Prioridad: P1 (dentro de un módulo del programa basta un área con P1, P2 o P3)
  - cada flujo declara su error path
  - topes: spec ≤ 80 KB, ninguna línea > 1.500 caracteres
  - glosario: todo término definido en CONTEXT aparece en el SPEC (en un módulo no se comprueba: el
    glosario es de todo el programa)

Exit 0 PASS · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_KB, MAX_CHARS_LINEA = 80, 1500
CODIGO = re.compile(r"`[^`]*`")


def sin_codigo(texto: str) -> str:
    return CODIGO.sub("``", texto)


def seccion(texto: str, numero: int) -> str:
    m = re.search(rf"^## {numero}\.?\s+(.*)$", texto, flags=re.MULTILINE)
    if not m:
        return ""
    siguiente = re.search(rf"^## {numero + 1}\.?\s", texto[m.end():], flags=re.MULTILINE)
    return texto[m.end(): m.end() + siguiente.start()] if siguiente else texto[m.end():]


def es_modulo(carpeta: Path) -> bool:
    """Carpeta de un módulo del programa: en `.specfounder/modulos/<id>/` o ya emitida (con su CONTRATO.md)."""
    return (carpeta / "SPEC.draft.md").is_file() or (carpeta / "CONTRATO.md").is_file()


def validar(spec: str, contexto: str = "", modulo: bool = False) -> list[tuple[bool, str]]:
    r: list[tuple[bool, str]] = []
    cuerpo = sin_codigo(spec)

    placeholders = sorted(set(re.findall(r"\{\{[^}]*\}\}", cuerpo)))
    r.append((not placeholders, f"sin placeholders {{{{…}}}} (encontrados: {', '.join(placeholders[:3]) or 'ninguno'})"))
    cabos = sorted(set(re.findall(r"\b(TBD|por definir|pendiente de definir)\b", cuerpo, flags=re.IGNORECASE)))
    r.append((not cabos, f"sin cabos sueltos «TBD/por definir» (encontrados: {', '.join(cabos[:3]) or 'ninguno'})"))

    faltan = [n for n in range(1, 7) if not seccion(spec, n)]
    r.append((not faltan, f"las 6 secciones numeradas están presentes (faltan: {faltan or 'ninguna'})"))

    s1 = seccion(spec, 1)
    if s1:
        m = re.search(r"\*\*Visión[^*\n]*\*\*:?|^###\s+Visión.*$", s1, flags=re.MULTILINE)
        vision = s1[m.end():] if m else s1
        vision = re.split(r"^###|^- \*\*", vision, maxsplit=1, flags=re.MULTILINE)[0]
        parrafos = [p for p in re.split(r"\n\s*\n", vision.strip()) if p.strip()]
        r.append((0 < len(parrafos) <= 2, f"la Visión tiene {len(parrafos)} párrafos (máximo 2)"))
    else:
        r.append((False, "la Visión tiene párrafos (sección 1 ausente)"))

    scs = re.findall(r"\*\*SC-\d+", spec)
    r.append((len(scs) >= 2, f"criterios de éxito SC-n: {len(scs)} (mínimo 2)"))

    fuera = seccion(spec, 1)
    bloque_fuera = re.search(r"Fuera de alcance.*?(?=^###|^## |\Z)", fuera, flags=re.MULTILINE | re.DOTALL)
    items = len(re.findall(r"^\s*-\s+\S", bloque_fuera.group(0), flags=re.MULTILINE)) if bloque_fuera else 0
    r.append((items >= 1, f"fuera de alcance con ítems: {items} (mínimo 1)"))

    # Un módulo P3 del programa no tiene por qué contener nada P1: su prioridad está en el contrato.
    pide = "P1, P2 o P3" if modulo else "P1"
    n = len(re.findall(r"Prioridad:\s*P[123]\b" if modulo else r"Prioridad:\s*P1\b", spec))
    r.append((n >= 1, f"módulos con Prioridad: {pide}: {n} (mínimo 1)"))

    flujos = re.findall(r"^###?\s+Flujo[^\n]*\n(.*?)(?=^###|^## |\Z)", spec, flags=re.MULTILINE | re.DOTALL)
    sin_error = [i + 1 for i, f in enumerate(flujos) if not re.search(r"\berror\b|\bfallo\b|\bfallback\b", f, flags=re.IGNORECASE)]
    r.append((bool(flujos) and not sin_error,
              f"cada flujo declara su error path ({len(flujos)} flujos; sin error path: {sin_error or 'ninguno'})"
              + (" — formato: «- **[Error en paso N: causa]:** El sistema…»" if sin_error else "") if flujos
              else "hay al menos un flujo de usuario"))

    kb = len(spec.encode("utf-8")) / 1024
    r.append((kb <= MAX_KB, f"tamaño del spec: {kb:.0f} KB (máximo {MAX_KB})"))
    larga = next((i + 1 for i, ln in enumerate(spec.splitlines()) if len(ln) > MAX_CHARS_LINEA), None)
    r.append((larga is None, f"ninguna línea supera {MAX_CHARS_LINEA} caracteres" + (f" (primera: línea {larga})" if larga else "")))

    if contexto:
        definidos = re.findall(r"^\s*[-*]?\s*\*\*(.+?)\*\*", contexto, flags=re.MULTILINE)
        huerfanos = sorted({t.strip().rstrip(":") for t in definidos if t.strip().rstrip(":") and t.strip().rstrip(":") not in spec})
        r.append((not huerfanos, f"todo término del glosario aparece en el spec (huérfanos: {', '.join(huerfanos[:4]) or 'ninguno'})"))
    return r


def localizar(ruta: Path) -> tuple[Path | None, Path | None]:
    """(spec, glosario). El borrador manda; sin él, el spec ya emitido: es lo único que hay en un clon sin .specfounder/."""
    sf = ruta / ".specfounder"
    parejas = ((ruta / "SPEC.draft.md", None),  # carpeta de un módulo: el glosario es de todo el programa
               (sf / "SPEC.draft.md", sf / "CONTEXT.draft.md"), (ruta / "SPEC.md", ruta / "CONTEXT.md"))
    spec_f, contexto_f = next((p for p in parejas if p[0].is_file()), (None, None))
    return spec_f, contexto_f if contexto_f and contexto_f.is_file() else None


def cargar(ruta: Path) -> tuple[str, str, str]:
    """(spec, glosario, error)"""
    spec_f, contexto_f = localizar(ruta)
    if not spec_f:
        return "", "", f"no existe {ruta / '.specfounder' / 'SPEC.draft.md'} ni {ruta / 'SPEC.md'}"
    return spec_f.read_text(encoding="utf-8"), contexto_f.read_text(encoding="utf-8") if contexto_f else "", ""


def self_test() -> int:
    import tempfile
    bueno = """# SPEC — Demo

## 1. Visión del Producto
- **Visión (≤ 2 párrafos):** Registrar gastos compartidos sin hojas de cálculo.
El saldo es siempre exacto y visible.

Saldar cuentas a mano genera discusiones; esto las elimina.

### Criterios de éxito (medibles)
- **SC-1:** registrar un gasto toma < 30s
- **SC-2:** el saldo es correcto en el 100% de los cierres

### Fuera de alcance (v1)
- No hay app nativa móvil

## 2. Usuarios y Casos de Uso
- **Miembro:** registra gastos, consulta saldo

## 3. Funcionalidades por Módulo
### Módulo: Gastos — Prioridad: P1
- El usuario puede registrar un gasto

### Módulo: Reportes — Prioridad: P2
- El sistema calcula el saldo

## 4. Flujos de Usuario
### Flujo: Registrar gasto
1. El usuario abre el grupo
- **[Error en paso 1]:** El sistema muestra que no hay conexión

## 5. Arquitectura
- **Plataforma:** web

## 6. Requisitos No Funcionales
- **Concurrencia:** 50 usuarios
"""
    ok = validar(bueno, "- **Gasto:** movimiento de dinero registrado\n")
    fallos = [m for good, m in ok if not good]
    assert not fallos, fallos

    # La forma de la plantilla: Visión en una sola línea, seguida de los demás campos.
    una_linea = bueno.replace("\nEl saldo es siempre exacto y visible.\n\nSaldar cuentas a mano genera discusiones; esto las elimina.\n",
                              "\n- **Usuario principal:** cualquier miembro\n")
    assert una_linea != bueno and not [m for good, m in validar(una_linea) if not good]
    vacia = una_linea.replace(" Registrar gastos compartidos sin hojas de cálculo.", "")
    assert any("0 párrafos" in m for good, m in validar(vacia) if not good)

    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "SPEC.draft.md").write_text(bueno, encoding="utf-8")
        assert cargar(p) == (bueno, "", ""), "una carpeta de módulo se valida sola"
        assert cargar(p / "nada")[2].startswith("no existe")
        # Sin borrador vale el spec emitido, con su glosario; si están los dos, manda el borrador.
        (p / "SPEC.draft.md").unlink()
        (p / "SPEC.md").write_text(bueno, encoding="utf-8")
        assert cargar(p) == (bueno, "", "")
        (p / "CONTEXT.md").write_text("- **Cuentas:** no aparece\n", encoding="utf-8")
        assert cargar(p) == (bueno, "- **Cuentas:** no aparece\n", "")
        (p / ".specfounder").mkdir()
        (p / ".specfounder" / "SPEC.draft.md").write_text("borrador", encoding="utf-8")
        assert cargar(p) == ("borrador", "", ""), "el glosario emitido no es el del borrador"

    sin_p1 = bueno.replace("Prioridad: P1", "Prioridad: P3")
    assert all(ok for ok, _ in validar(sin_p1, modulo=True)) and not all(ok for ok, _ in validar(sin_p1))

    malo = bueno.replace("## 5. Arquitectura", "## 5. Arquitectura pendiente de definir", 1)
    malo = malo.replace("{{placeholder}}", "", 1).replace("- **[Error en paso 1]:** El sistema muestra que no hay conexión", "", 1)
    malo = malo.replace("### Módulo: Gastos — Prioridad: P1", "### Módulo: Gastos — Prioridad: P2", 1)
    malo = malo.replace("- **SC-1:** registrar un gasto toma < 30s\n- **SC-2:**", "- **SC-1:**", 1)
    malo = "{{plantilla}} " + malo
    malo = malo.replace("El saldo es siempre exacto y visible.\n\nSaldar", "El saldo es visible.\n\nSaldar\n\nY además\n\notro párrafo más\n\ny otro más", 1)
    fallos = " | ".join(m for good, m in validar(malo, "- **Grupo:** conjunto\n- **Cuentas:** no aparece en el spec\n") if not good)
    for esperado in ("sin placeholders", "criterios de éxito SC-n: 1", "módulos con Prioridad: P1: 0",
                     "sin error path", "la Visión tiene 5 párrafos", "sin cabos sueltos",
                     "huérfanos: Cuentas"):
        assert esperado in fallos, (esperado, fallos)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    spec, contexto, error, carpeta, f = "", "", "", Path("."), None
    if "--spec" in args:
        i = args.index("--spec")
        if i + 1 >= len(args):
            print(__doc__, file=sys.stderr)
            return 2
        f = Path(args[i + 1]).expanduser()
        spec = f.read_text(encoding="utf-8") if f.is_file() else ""
        error = "" if f.is_file() else f"no existe {f}"
        carpeta = f.parent
        args = args[:i] + args[i + 2:]
    else:
        ruta = Path(args[0] if args else ".").expanduser().resolve()
        spec, contexto, error = cargar(ruta)
        carpeta, f = ruta, localizar(ruta)[0]
    if error:
        print(f"✗ {error}", file=sys.stderr)
        return 1
    if not spec:
        print("✗ el spec está vacío", file=sys.stderr)
        return 1
    resultados = validar(spec, contexto, es_modulo(carpeta))
    fallos = [m for ok, m in resultados if not ok]
    for m in fallos:
        print(f"✗ {m}")
    if fallos:
        print(f"\nFAIL (G1): {len(fallos)} de {len(resultados)} comprobaciones en rojo · {f}", file=sys.stderr)
        return 1
    print(f"PASS (G1): {len(resultados)} comprobaciones · {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
