#!/usr/bin/env python3
"""riesgos.py — matriz de riesgo opcional (RIESGOS.md): niveles, forma, evidencia y cierre, sin modelo.

Uso:
  riesgos.py calcular [RUTA]             escribe el nivel de cada riesgo y muestra la matriz ordenada por tipo
  riesgos.py validar [RUTA] [--borrador] forma, exigencias por nivel y cobertura (--borrador: aún sin aprobar)
  riesgos.py verificar CR-n --comando "<cmd>" --resultado "<salida>" [RUTA]   anota la evidencia de un control
  riesgos.py cerrar [RUTA]               ¿está probado lo que cada nivel exige?
  riesgos.py --self-test

RUTA es el proyecto o la carpeta de un módulo; por defecto, la actual. Formato (una línea por elemento):
  `Aprobada: Ana Pérez, 2027-01-15`
  `- **Clientes** · R-1, R-2`   o   `- **Ayuda** · sin riesgo: <motivo>`   o   `· pendiente: <motivo>`
  `- **R-1:** qué puede pasar · seguridad · P4×I4 · residual: P1×I4 · origen: S3.Clientes · controles: CR-1`
  `- **R-2:** … · proyecto · P3×I4 · origen: S1.Supuestos · acción: … · responsable: Ana · fecha: 2027-02-01`
  `- **CR-1:** propiedad que se exige · tipo: prueba · comprueba: cómo se observa`
Campos opcionales de un riesgo: `porque:` (obligatorio con I5), `medida:` (moderado sin control propio),
`aceptado: Nombre, AAAA-MM-DD, motivo` y `resuelto: AAAA-MM-DD, qué pasó` (solo proyecto).

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tareas as tareas_mod  # noqa: E402

TIPOS = ("seguridad", "tecnico", "proyecto")
TIPOS_CONTROL = ("prueba", "analisis", "config", "operacion")  # operacion: se observa tras desplegar
CAMPOS = ("residual", "origen", "controles", "porque", "medida", "accion", "responsable", "fecha", "aceptado",
          "resuelto", "tipo", "comprueba", "evidencia", "sin riesgo", "pendiente")
PI = re.compile(r"P([1-5])\s*[×xX*]\s*I([1-5])(?:\s*=\s*(\d+)\s+([A-Za-zíÍ]+))?")
ELEMENTO = re.compile(r"^\s*[-*]\s+\*\*(.+?):?\*\*:?\s*(.*)$")
NO_PERSONA = {"agente", "el agente", "ia", "claude", "asistente", "modelo", "usuario", "el usuario", "equipo", "el equipo", "nombre", "yo", "tbd"}
SIN_VALOR = {"ok", "pass", "passed", "bien", "listo", "hecho", "si", "verde", "correcto", "funciona", "probado", "exito"}


# ---------- lectura ----------

def partir(texto: str, conocidos: tuple[str, ...] = CAMPOS) -> tuple[list[str], dict[str, str]]:
    """`a · b · campo: valor` → (["a", "b"], {"campo": "valor"}). Un campo desconocido queda como texto."""
    libres, campos = [], {}
    for parte in re.split(r"\s+·\s+", texto.strip().lstrip("· ")):
        clave, sep, valor = parte.partition(":")
        clave = tareas_mod.normal(clave)
        if sep and clave in conocidos:
            campos[clave] = valor.strip()
        elif parte.strip():
            libres.append(parte.strip())
    return libres, campos


def elementos(texto: str, conocidos: tuple[str, ...] = CAMPOS) -> list[tuple[str, list[str], dict[str, str]]]:
    """[(nombre en negrita, textos, campos)] de cada línea `- **X** …`; lo comentado no cuenta."""
    limpio = re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)
    return [(m.group(1).strip(), *partir(m.group(2), conocidos)) for m in map(ELEMENTO.match, limpio.splitlines()) if m]


def nivel(p: int, i: int) -> str:
    n = p * i
    return "Crítico" if n >= 16 else "Alto" if n >= 10 else "Moderado" if n >= 5 else "Bajo"


def leer(texto: str) -> dict:
    d: dict = {"riesgos": [], "controles": [], "cobertura": []}
    for nombre, libres, campos in elementos(texto):
        if re.fullmatch(r"R-\d+", nombre):
            r = {"id": nombre, "texto": libres[0] if libres else "", "tipo": "", "p": 0, "i": 0, "escrito": None, **campos}
            for x in libres[1:]:
                m = PI.fullmatch(x)
                if m:
                    r["p"], r["i"] = int(m.group(1)), int(m.group(2))
                    r["escrito"] = f"{m.group(3)} {m.group(4)}" if m.group(3) else None
                elif tareas_mod.normal(x) in TIPOS:
                    r["tipo"] = tareas_mod.normal(x)
            r["nivel"] = nivel(r["p"], r["i"]) if r["p"] else ""
            r["ids"] = re.findall(r"CR-\d+", campos.get("controles", ""))
            d["riesgos"].append(r)
        elif re.fullmatch(r"CR-\d+", nombre):
            d["controles"].append({"id": nombre, "texto": libres[0] if libres else "", **campos,
                                   "tipo": tareas_mod.normal(campos.get("tipo", ""))})
        else:
            d["cobertura"].append((nombre, re.findall(r"\bR-\d+\b", " ".join(libres)), campos))
    m = re.search(r"^Aprobada:\s*(.+)$", re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL), flags=re.MULTILINE)
    d["aprobada"] = m.group(1).strip() if m else ""
    return d


# ---------- reglas compartidas con observabilidad.py ----------

def fecha(texto: str) -> date | None:
    m = re.search(r"\b\d{4}-\d{2}-\d{2}\b", texto)
    try:
        return date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def firma(texto: str, con_motivo: bool = False) -> bool:
    """`Nombre, AAAA-MM-DD[, motivo]`, con una persona y no un rol genérico ni el propio agente."""
    partes = [x.strip() for x in texto.split(",", 2)]
    persona = tareas_mod.normal(partes[0])
    return (len(persona) >= 3 and persona not in NO_PERSONA and len(partes) >= 2 and fecha(partes[1]) is not None
            and (not con_motivo or (len(partes) == 3 and len(partes[2]) >= 10)))


def evidencia_ok(texto: str) -> bool:
    """`AAAA-MM-DD `comando` → resultado`, con un resultado que diga algo."""
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) `([^`]+)` → (.+)", texto.strip())
    return bool(m and fecha(m.group(1)) and resultado_util(m.group(3)))


def resultado_util(texto: str) -> bool:
    plano = tareas_mod.normal(texto)
    return len(plano) >= 6 and not set(plano.split()) <= SIN_VALOR


def repetidos(ids: list[str]) -> list[str]:
    return sorted({i for i in ids if ids.count(i) > 1})


def anotar_evidencia(f: Path, ident: str, comando: str, resultado: str) -> str:
    """Escribe o sustituye la evidencia en la línea del control. Devuelve el error, o «»."""
    una_linea = [re.sub(r"\s+", " ", x).replace("`", "'").replace(" · ", " - ").strip() for x in (comando, resultado)]
    if not una_linea[0] or not resultado_util(una_linea[1]):
        return "la evidencia necesita el comando y un resultado concreto (p. ej. «12 passed»), no un simple «ok»"
    lineas, dentro = f.read_text(encoding="utf-8").split("\n"), False
    for n, ln in enumerate(lineas):
        comentada = dentro or "<!--" in ln
        dentro = (dentro or "<!--" in ln) and "-->" not in ln
        if not comentada and re.match(rf"^\s*[-*]\s+\*\*{ident}:?\*\*", ln):
            base = re.sub(r"\s+·\s+evidencia:.*$", "", ln.rstrip())
            lineas[n] = f"{base} · evidencia: {date.today().isoformat()} `{una_linea[0]}` → {una_linea[1]}"
            f.write_text("\n".join(lineas), encoding="utf-8")
            return ""
    return f"no existe {ident} en {f.name}"


def modulos_spec(spec: str) -> list[str]:
    titulos = re.findall(r"^### (.+)$", tareas_mod.seccion(spec, 3), flags=re.MULTILINE)
    # Los flujos llevan su propia sección; si alguno cuelga de la 3, no es una parte aparte que cubrir.
    return [re.sub(r"\s*[—–].*$", "", t).strip() for t in titulos if not tareas_mod.normal(t).startswith("flujo")]


def clave_modulo(nombre: str) -> str:
    return re.sub(r"^area\s+", "", tareas_mod.nombre_corto(nombre))


def origen_ok(spec: str, origen: str) -> bool:
    """`S3.Clientes` existe en el SPEC, o es código con `archivo:línea`."""
    if re.search(r"[\w./-]+\.\w+:\d+", origen):
        return True
    destinos = tareas_mod.destinos(origen)
    return bool(destinos) and all(tareas_mod.fragmento(spec, n, x) for n, x in destinos)


# ---------- validar y cerrar ----------

def fallos_riesgo(r: dict, controles: dict[str, dict], spec: str, borrador: bool = False) -> list[str]:
    f: list[str] = []
    if not r["texto"] or r["tipo"] not in TIPOS or not r["p"]:
        return ["le falta el texto, el tipo (seguridad, técnico o proyecto) o P×I"]
    valor = f"{r['p'] * r['i']} {r['nivel']}"
    if r["escrito"] != valor:
        f.append(f"el nivel escrito no es {valor}: ejecuta calcular")
    if not r.get("origen"):
        f.append("sin origen")
    elif spec and not origen_ok(spec, r["origen"]):
        f.append(f"el origen «{r['origen']}» no está en el SPEC: usa S<n>.<encabezado o palabra de esa sección>, o archivo:línea")
    if r["i"] == 5 and len(r.get("porque", "")) < 15:
        f.append("I5 exige «porque:» con el daño irreversible")
    perdidos = [c for c in r["ids"] if c not in controles]
    if perdidos:
        f.append(f"cita controles que no existen: {', '.join(perdidos)}")
    if "aceptado" in r:
        if not firma(r["aceptado"], con_motivo=True):
            f.append("«aceptado:» necesita persona, fecha y motivo")
        return f
    if r["nivel"] == "Bajo":
        return f
    if r["tipo"] == "proyecto":
        faltan = [c for c in ("accion", "responsable") if not r.get(c)] + ([] if fecha(r.get("fecha", "")) else ["fecha"])
        if borrador:  # quién y cuándo los pone el usuario al revisarlo
            faltan = [c for c in faltan if c == "accion"]
        if faltan:
            f.append(f"falta {', '.join(faltan)}")
        return f
    if r["nivel"] == "Moderado":
        if not r["ids"] and not r.get("medida"):
            f.append("un moderado lleva control, «medida:» o «aceptado:»")
        return f
    if not [c for c in r["ids"] if controles.get(c, {}).get("tipo") in ("prueba", "analisis", "config")]:
        f.append("necesita un control de tipo prueba, analisis o config (operacion solo avisa)")
    m = PI.fullmatch(r.get("residual", ""))
    if not m:
        f.append("falta el residual (P×I con los controles puestos)")
    else:
        p, i = int(m.group(1)), int(m.group(2))
        if p > r["p"] or i > r["i"]:
            f.append("el residual no puede superar al riesgo inicial")
        elif r["nivel"] == "Crítico" and p * i > 9:
            f.append(f"un crítico debe bajar a 9 o menos (queda en {p * i}), o aceptarse")
    return f


def validar(ruta: Path, borrador: bool = False) -> tuple[list[tuple[bool, str]], list[str]]:
    """(comprobaciones, avisos). Los avisos son deuda visible: no ponen nada en rojo."""
    f = tareas_mod.buscar_control(ruta, "CR")
    if not f:
        return [(False, "no encontré RIESGOS.md")], []
    d = leer(f.read_text(encoding="utf-8"))
    spec_f = tareas_mod.buscar_spec(ruta)
    spec = spec_f.read_text(encoding="utf-8") if spec_f else ""
    controles = {c["id"]: c for c in d["controles"]}
    ids = [r["id"] for r in d["riesgos"]]
    r: list[tuple[bool, str]] = []

    def anota(malos: list[str], bien: str) -> None:
        r.append((not malos, bien if not malos else " | ".join(malos[:5]) + (f" | … y {len(malos) - 5} más" if len(malos) > 5 else "")))

    anota([f"id repetido: {x}" for x in repetidos(ids + [c["id"] for c in d["controles"]])], "ids sin repetir")
    anota([f"{x['id']}: {m}" for x in d["riesgos"] for m in fallos_riesgo(x, controles, spec, borrador)], f"{len(ids)} riesgos completos")
    citados = {c for x in d["riesgos"] for c in x["ids"]}
    anota([f"{c['id']}: {m}" for c in d["controles"] for mal, m in (
        (not c["texto"], "sin texto"), (c["tipo"] not in TIPOS_CONTROL, f"tipo debe ser {', '.join(TIPOS_CONTROL)}"),
        (not c.get("comprueba"), "falta «comprueba:»"), (c["id"] not in citados, "ningún riesgo lo cita"),
        ("evidencia" in c and not evidencia_ok(c["evidencia"]), "evidencia sin fecha, comando y resultado: usa verificar")) if mal],
        f"{len(controles)} controles comprobables")
    malos, vistos, en_cobertura = [], set(), set()
    for nombre, rs, campos in d["cobertura"]:
        vistos.add(clave_modulo(nombre))
        en_cobertura |= set(rs)
        malos += [f"cobertura de {nombre}: {x} no existe" for x in rs if x not in ids]
        if not rs and not any(len(campos.get(c, "")) >= 10 for c in ("sin riesgo", "pendiente")):
            malos.append(f"cobertura de {nombre}: pon sus R-n, o «sin riesgo:» o «pendiente:» con su motivo")
    malos += [f"sin cobertura: {m}" for m in modulos_spec(spec) if clave_modulo(m) not in vistos]
    malos += [f"{x} no aparece en la cobertura" for x in ids if x not in en_cobertura]
    anota(malos, f"cobertura: {len(vistos)} partes del spec revisadas")
    if not spec:
        r.append((False, "no encontré el SPEC: la matriz se valida contra él"))
    if not d["cobertura"]:
        r.append((False, "la cobertura está vacía"))
    if not borrador:
        r.append((firma(d["aprobada"]), "aprobada por una persona" if firma(d["aprobada"])
                  else "falta «Aprobada: Nombre, AAAA-MM-DD» (la da el usuario, no el agente)"))
    avisos = [f"{x['id']}: falta responsable o fecha, pregúntalo" for x in d["riesgos"] if borrador and x["tipo"] == "proyecto"
              and x["nivel"] != "Bajo" and "aceptado" not in x and not (x.get("responsable") and fecha(x.get("fecha", "")))]
    avisos += [f"pendiente de revisar: {n} — {c['pendiente']}" for n, _, c in d["cobertura"] if c.get("pendiente")]
    altos = sum(1 for x in d["riesgos"] if x["nivel"] in ("Crítico", "Alto"))
    if len(ids) >= 8 and altos > len(ids) / 2:
        avisos.append(f"{altos} de {len(ids)} riesgos son altos o críticos: repasa la rúbrica, así no se distingue lo urgente")
    return r, avisos


def cerrar(ruta: Path, hoy: date | None = None) -> tuple[list[tuple[bool, str]], list[str]]:
    r, avisos = validar(ruta)
    f = tareas_mod.buscar_control(ruta, "CR")
    if not f:
        return r, avisos
    d, hoy = leer(f.read_text(encoding="utf-8")), hoy or date.today()
    controles = {c["id"]: c for c in d["controles"]}
    malos = []
    for x in d["riesgos"]:
        if "aceptado" in x:
            avisos.append(f"{x['id']} {x['nivel']} aceptado: {x['aceptado']}")
            continue
        if x["tipo"] == "proyecto":
            limite = fecha(x.get("fecha", ""))
            if x["nivel"] in ("Crítico", "Alto") and limite and limite < hoy and not fecha(x.get("resuelto", "")):
                malos.append(f"{x['id']}: venció el {limite} y no dice «resuelto:»")
            continue
        firmes = [c for c in x["ids"] if controles.get(c, {}).get("tipo") != "operacion"]
        sin = [c for c in firmes if not evidencia_ok(controles.get(c, {}).get("evidencia", ""))]
        if x["nivel"] == "Crítico" and sin:
            malos.append(f"{x['id']} Crítico: sin evidencia {', '.join(sin)}")
        elif x["nivel"] == "Alto" and firmes and len(sin) == len(firmes):
            malos.append(f"{x['id']} Alto: ningún control verificado ({', '.join(sin)})")
        elif sin:
            avisos.append(f"{x['id']} {x['nivel']}: sin verificar {', '.join(sin)}")
    avisos += [f"{c['id']} se comprueba tras desplegar" for c in d["controles"] if c["tipo"] == "operacion" and not evidencia_ok(c.get("evidencia", ""))]
    r.append((not malos, "lo crítico y lo alto está verificado" if not malos else " | ".join(malos)))
    return r, avisos


def calcular(texto: str) -> str:
    """Escribe el nivel junto a cada P×I de una línea de riesgo; no toca nada más."""
    salida, dentro = [], False
    for ln in texto.split("\n"):
        comentada = dentro or "<!--" in ln
        dentro = (dentro or "<!--" in ln) and "-->" not in ln
        if not comentada and re.match(r"^\s*[-*]\s+\*\*R-\d+:?\*\*", ln):
            ln = re.sub(rf"(?<= · )P([1-5])\s*[×xX*]\s*I([1-5])(?:\s*=\s*\d+\s+[A-Za-zíÍ]+)?(?=\s+·|\s*$)",
                        lambda m: f"P{m.group(1)}×I{m.group(2)} = {int(m.group(1)) * int(m.group(2))} {nivel(int(m.group(1)), int(m.group(2)))}",
                        ln, count=1)
        salida.append(ln)
    return "\n".join(salida)


def matriz(d: dict) -> str:
    s = []
    for tipo in TIPOS:
        rs = sorted((x for x in d["riesgos"] if x["tipo"] == tipo), key=lambda x: -x["p"] * x["i"])
        if not rs:
            continue
        s.append(f"{tipo.upper()} ({len(rs)})")
        for x in rs:
            m = PI.match(x.get("residual", ""))
            queda = f" → {int(m.group(1)) * int(m.group(2))}" if m else ""
            trato = "aceptado" if "aceptado" in x else ", ".join(x["ids"]) or x.get("medida") or (
                f"{x['responsable']}, {x.get('fecha', '')}" if x.get("responsable") else "—")
            s.append(f"  {x['id']} · {x['p'] * x['i']} {x['nivel']}{queda} · {x['texto']} · {trato}")
    return "\n".join(s) or "Sin riesgos anotados."


def imprimir(r: list[tuple[bool, str]], avisos: list[str], nombre: str) -> int:
    for ok, m in r:
        print(f"{'✓' if ok else '✗'} {m}")
    for a in avisos:
        print(f"· {a}")
    n = sum(1 for ok, _ in r if not ok)
    print(f"FAIL: {nombre} ({n} en rojo)" if n else f"PASS: {nombre}")
    return 1 if n else 0


def opcion(args: list[str], nombre: str) -> str:
    """Saca `--nombre valor` de args."""
    if nombre not in args:
        return ""
    i = args.index(nombre)
    valor = args[i + 1] if i + 1 < len(args) else ""
    del args[i:i + 2]
    return valor


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    spec = """# SPEC
## 1. Visión
### Supuestos
- El banco dará acceso en enero
## 3. Funcionalidades
### Módulo: Clientes — Prioridad: P1
- Ver un cliente
### Área: Cobros — Prioridad: P1
- Cobrar una factura
### Módulo: Ayuda — Prioridad: P3
- Texto fijo
## 4. Flujos
"""
    doc = """# RIESGOS
<!-- - **R-9:** ejemplo · seguridad · P5×I5 -->
Aprobada: Ana Pérez, 2027-01-15

## Cobertura
- **Clientes** · R-1
- **Cobros** · R-2, R-3, R-4
- **Ayuda** · sin riesgo: texto fijo, sin datos ni acciones

## Riesgos
- **R-1:** Un usuario ve clientes de otra empresa | con barra · seguridad · P3×I4 · residual: P1×I4 · origen: S3.Clientes · controles: CR-1
- **R-2:** Un reintento cobra dos veces · técnico · P4×I4 · residual: P1xI4 · origen: S3.Cobros · controles: CR-2, CR-3
- **R-3:** El banco no da acceso a tiempo · proyecto · P3×I4 · origen: S1.Supuestos · acción: pedirlo ya · responsable: Luis Gil · fecha: 2027-02-01
- **R-4:** El recibo tarda · técnico · P2×I3 · origen: S3.Cobros · medida: se genera en segundo plano

## Controles
- **CR-1:** Cada consulta comprueba la empresa · tipo: prueba · comprueba: otra empresa recibe rechazo
- **CR-2:** Un cobro por referencia · tipo: prueba · comprueba: dos envíos, un movimiento
- **CR-3:** Aviso de cobros repetidos · tipo: operación · comprueba: la alerta salta en pruebas
"""
    calc = calcular(doc)
    assert "P3×I4 = 12 Alto" in calc and "P1xI4 ·" in calc and "P5×I5 -->" in calc and calcular(calc) == calc, calc
    assert [nivel(*x) for x in ((1, 4), (1, 5), (3, 3), (2, 5), (3, 5), (4, 4), (5, 5))] == \
        ["Bajo", "Moderado", "Moderado", "Alto", "Alto", "Crítico", "Crítico"]

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / ".specfounder").mkdir()
        (p / ".specfounder" / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        f = p / ".specfounder" / "RIESGOS.md"

        def rojos(texto: str, fn=validar, **kw) -> str:
            f.write_text(texto, encoding="utf-8")
            return " | ".join(m for ok, m in fn(p, **kw)[0] if not ok)

        assert not rojos(calc), rojos(calc)
        assert "ejecuta calcular" in rojos(doc)
        con = lambda a, b: calcular(calc.replace(a, b, 1))  # noqa: E731
        for texto, esperado in (
            (con("Aprobada: Ana Pérez, 2027-01-15", ""), "falta «Aprobada"),
            (con("Ana Pérez, 2027", "el agente, 2027"), "falta «Aprobada"),
            (con("- **Clientes** · R-1\n", ""), "sin cobertura: Módulo: Clientes"),
            (con("sin riesgo: texto fijo, sin datos ni acciones", "sin riesgo: no"), "cobertura de Ayuda"),
            (con("P3×I4 = 12 Alto · residual: P1×I4", "P3×I5 · residual: P1×I5"), "I5 exige"),
            (con("residual: P1xI4", "residual: P3×I4"), "9 o menos"),
            (con("residual: P1×I4", "residual: P4×I4"), "no puede superar"),
            (con("controles: CR-2, CR-3", "controles: CR-3"), "necesita un control de tipo"),
            (con("controles: CR-1", "controles: CR-1, CR-8"), "no existen: CR-8"),
            (con("S3.Clientes", "S3.Nada"), "no está en el SPEC"),
            (con(" · responsable: Luis Gil", ""), "falta responsable"),
            (con(" · medida: se genera en segundo plano", ""), "un moderado lleva"),
            (con("tipo: prueba · comprueba: otra", "tipo: magia · comprueba: otra"), "CR-1: tipo debe ser"),
            (con("**R-4:**", "**R-3:**"), "id repetido: R-3"),
            (con("residual: P1×I4 · origen", "aceptado: el usuario, 2027-01-01, no compensa hacerlo · origen"), "persona, fecha y motivo"),
            (con("otra empresa recibe rechazo", "otra empresa recibe rechazo · evidencia: ok"), "evidencia sin fecha"),
        ):
            assert esperado in rojos(texto), (esperado, rojos(texto))
        assert not rojos(con("Aprobada: Ana Pérez, 2027-01-15", ""), borrador=True)
        assert not rojos(con(" · responsable: Luis Gil · fecha: 2027-02-01", ""), borrador=True)
        assert "falta accion" in rojos(con(" · acción: pedirlo ya", ""), borrador=True)
        assert not rojos(con("residual: P1×I4 · origen", "aceptado: Ana Pérez, 2027-01-01, dura un mes · origen"))
        assert not rojos(con("origen: S3.Clientes", "origen: src/clientes.py:42"))
        # Un spec sin nada que proteger: basta con la cobertura.
        vacio = "Aprobada: Ana Pérez, 2027-01-15\n" + "".join(f"- **{m}** · sin riesgo: solo muestra texto fijo\n" for m in ("Clientes", "Cobros", "Ayuda"))
        assert not rojos(vacio) and not rojos(vacio, cerrar)

        antes, despues = date(2027, 1, 20), date(2027, 3, 1)
        assert "R-1 Alto" in rojos(calc, cerrar, hoy=antes) and "R-2 Crítico: sin evidencia CR-2" in rojos(calc, cerrar, hoy=antes)

        def correr(*args: str) -> tuple[int, str]:
            s = io.StringIO()
            with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
                return main(["riesgos.py", *args]), s.getvalue()

        f.write_text(doc, encoding="utf-8")
        assert correr("calcular", tmp)[0] == 0 and f.read_text(encoding="utf-8") == calc
        assert correr("validar", tmp)[0] == 0
        assert correr("verificar", "CR-1", tmp, "--comando", "pytest", "--resultado", "ok")[0] == 1
        assert correr("verificar", "CR-7", tmp, "--comando", "pytest", "--resultado", "3 passed")[0] == 1
        assert correr("verificar", tmp)[0] == 2 and correr("nada")[0] == 2
        for c in ("CR-1", "CR-2", "CR-2"):  # la segunda vez sustituye
            assert correr("verificar", c, tmp, "--comando", "pytest -k x", "--resultado", "3 passed\n en 2s")[0] == 0
        final = f.read_text(encoding="utf-8")
        assert final.count("evidencia:") == 2 and "`pytest -k x` → 3 passed en 2s" in final, final
        assert not rojos(final, cerrar, hoy=antes), rojos(final, cerrar, hoy=antes)
        assert "R-3: venció" in rojos(final, cerrar, hoy=despues)
        assert not rojos(final.replace("fecha: 2027-02-01", "fecha: 2027-02-01 · resuelto: 2027-01-30, acceso dado"), cerrar, hoy=despues)
        assert any("CR-3 se comprueba tras desplegar" in a for a in cerrar(p, antes)[1])
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args or args[0] not in ("calcular", "validar", "verificar", "cerrar"):
        print(__doc__)
        return 2
    cmd, resto = args[0], args[1:]
    comando, resultado = opcion(resto, "--comando"), opcion(resto, "--resultado")
    borrador = "--borrador" in resto
    ident = next((a for a in resto if re.fullmatch(r"CR-\d+", a)), None)
    ruta = Path(next((a for a in resto if a not in (ident, "--borrador")), ".")).expanduser().resolve()
    if cmd == "verificar" and not (ident and comando and resultado):
        print('uso: riesgos.py verificar CR-n --comando "<cmd>" --resultado "<salida>" [RUTA]', file=sys.stderr)
        return 2
    f = tareas_mod.buscar_control(ruta, "CR")
    if not f:
        print(f"✗ no encontré RIESGOS.md en {ruta} (busqué en ./.specfounder/, ./ y ./docs/)", file=sys.stderr)
        return 1
    if cmd == "calcular":
        texto = f.read_text(encoding="utf-8")
        nuevo = calcular(texto)
        if nuevo != texto:
            f.write_text(nuevo, encoding="utf-8")
        print(matriz(leer(nuevo)))
        return 0
    if cmd == "verificar":
        error = anotar_evidencia(f, ident, comando, resultado)
        print(f"✗ {error}" if error else f"{ident} verificado", file=sys.stderr if error else sys.stdout)
        return 1 if error else 0
    r, avisos = cerrar(ruta) if cmd == "cerrar" else validar(ruta, borrador)
    return imprimir(r, avisos, "cierre de la matriz de riesgo" if cmd == "cerrar" else "matriz de riesgo")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
