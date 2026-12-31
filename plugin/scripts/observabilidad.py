#!/usr/bin/env python3
"""observabilidad.py — contrato opcional de observabilidad (OBSERVABILIDAD.md) con OpenTelemetry, sin modelo.

Uso:
  observabilidad.py validar [RUTA] [--borrador]   ¿el contrato está completo? (--borrador: aún sin aprobar)
  observabilidad.py verificar CO-n --comando "<cmd>" --resultado "<salida>" [RUTA]   anota la evidencia
  observabilidad.py cerrar [RUTA]                 ¿están probados los controles? ¿algún envío inmediato en el código?
  observabilidad.py --self-test

RUTA es el proyecto o la carpeta de un módulo; por defecto, la actual. Formato (una línea por elemento):
  `Aprobada: Ana Pérez, 2027-01-15`
  `Base: ../clientes/OBSERVABILIDAD.md`   solo si el arranque ya lo define otro documento
  `- **Arranque** · interruptor: OBSERVABILIDAD_ACTIVA · envío: lotes · presupuesto: 1%`
  `- **Entorno API** · lenguaje: … · versión: … · estado: trazas estable, métricas estable · consultado: 2027-01-10, URL`
  `- **Cobrar factura** · origen: S4.Cobrar-factura · pasos: cobro.recibir > cobro.autorizar (externo) > cobro.avisar (después)
     · datos: cobro.id, cobro.estado · métrica: cobro.duracion · etiquetas: cobro.estado · controles: CO-5, CO-6`
  `- **Ver ayuda** · sin observar: <motivo>`
  `- **CO-1:** qué se exige · prueba: apagada · comprueba: cómo se observa`
Pruebas: apagada, destino, impacto (una vez, con el arranque) · privacidad · pasos, error (por flujo) · alerta (`cubre: CR-n`).

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import riesgos  # noqa: E402
import tareas as tareas_mod  # noqa: E402

CAMPOS = ("interruptor", "envio", "presupuesto", "lenguaje", "version", "estado", "consultado", "origen", "pasos", "datos",
          "metrica", "etiquetas", "controles", "sin observar", "prueba", "comprueba", "cubre", "evidencia")
DEL_ARRANQUE, DEL_FLUJO = ("apagada", "destino", "impacto"), ("pasos", "error")
PRUEBAS = (*DEL_ARRANQUE, "privacidad", *DEL_FLUJO, "alerta")
NOMBRE = re.compile(r"[a-z][a-z_]*(?:\.[a-z][a-z_]*)+")  # fijo y en minúsculas: sin ids ni valores
MARCAS = ("externo", "despues")
SENSIBLES = {"email", "correo", "mail", "telefono", "phone", "movil", "tarjeta", "card", "cvv", "pan", "iban", "cuenta_bancaria",
             "clave", "contrasena", "password", "token", "secreto", "secret", "cookie", "nombre", "apellido", "name", "cedula",
             "dni", "nif", "rif", "pasaporte", "direccion", "address", "ip", "nacimiento"}
MAX_PASOS, MIN_PASOS, MUCHOS_FLUJOS, MAX_PRESUPUESTO = 8, 3, 6, 1.0

# Envío inmediato: bloquea la operación mientras viaja el dato. Nombres de los SDK oficiales.
INMEDIATO = re.compile(r"Simple(?:Span|Log|LogRecord|ActivityExport|LogRecordExport)Processor|ExportProcessorType\.Simple"
                       r"|\bWithSyncer\s*\(|\bwith_simple_exporter\b|\botel_simple_processor\b|_PROCESSOR\s*[=:]\s*[\"']?simple\b", re.IGNORECASE)
CODIGO = {".py", ".php", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".java", ".kt", ".scala", ".rs", ".go", ".rb", ".cs", ".fs", ".ex",
          ".exs", ".erl", ".swift", ".cpp", ".cc", ".h", ".hpp", ".yml", ".yaml", ".toml", ".ini", ".json", ".properties", ".conf", ".sh"}
IGNORAR = {"node_modules", "vendor", "target", "dist", "build", "venv", "__pycache__", "tests", "test", "spec", "__tests__", "docs", "specfounder-v2"}


def leer(texto: str) -> dict:
    d: dict = {"arranque": None, "entornos": [], "flujos": [], "controles": []}
    for nombre, libres, campos in riesgos.elementos(texto, CAMPOS):
        plano = tareas_mod.normal(nombre)
        if re.fullmatch(r"CO-\d+", nombre):
            d["controles"].append({"id": nombre, "texto": libres[0] if libres else "", **campos,
                                   "prueba": tareas_mod.normal(campos.get("prueba", ""))})
        elif plano == "arranque":
            d["arranque"] = campos
        elif plano.startswith("entorno"):
            d["entornos"].append((nombre, campos))
        else:
            d["flujos"].append((nombre, campos))
    limpio = re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)
    for campo in ("Aprobada", "Base"):
        m = re.search(rf"^{campo}:[ \t]*(.+)$", limpio, flags=re.MULTILINE)
        d[campo.lower()] = m.group(1).strip() if m else ""
    return d


def lista(texto: str) -> list[str]:
    return [x.strip().strip("`") for x in texto.split(",") if x.strip()]


def leer_pasos(texto: str) -> list[tuple[str, str]]:
    """`a.b > c.d (externo)` → [("a.b", ""), ("c.d", "externo")]."""
    pasos = []
    for x in texto.split(">"):
        m = re.fullmatch(r"\s*`?([^\s`(]+)`?\s*(?:\(([^)]*)\))?\s*", x)
        pasos.append((m.group(1), tareas_mod.normal(m.group(2) or "")) if m else (x.strip(), "?"))
    return pasos


def madurez(estado: str) -> dict[str, str]:
    """`trazas beta, métricas estable; …` → {"trazas": "beta", "metricas": "estable"}. El resto es comentario."""
    return dict(re.findall(r"\b(trazas|metricas)\s+(\w+)", tareas_mod.normal(estado)))


def sensible(nombre: str) -> bool:
    partes = nombre.lower().split(".")
    return bool(SENSIBLES & {*partes, *(p for x in partes for p in x.split("_"))})


def flujos_spec(spec: str) -> list[str]:
    return [t.strip() for t in re.findall(r"^### Flujo:\s*(.+)$", tareas_mod.seccion(spec, 4), flags=re.MULTILINE)]


def fallos_flujo(c: dict[str, str], controles: dict[str, dict]) -> list[str]:
    f = []
    pasos = leer_pasos(c.get("pasos", ""))
    malos = [n or "(vacío)" for n, _ in pasos if not NOMBRE.fullmatch(n)]
    if malos:
        f.append(f"pasos con nombre no válido: {', '.join(malos[:3])} (minúsculas y puntos, como cobro.autorizar)")
    raras = [m for _, m in pasos if m and m not in MARCAS]
    if raras:
        f.append(f"marca de paso desconocida: ({raras[0]}); usa (externo) o (después)")
    if len(pasos) > MAX_PASOS:
        f.append(f"{len(pasos)} pasos: el máximo es {MAX_PASOS}, deja los que ayudan a encontrar un fallo")
    datos, etiquetas = lista(c.get("datos", "")), lista(c.get("etiquetas", ""))
    if not any(x.endswith(".id") for x in datos):
        f.append("«datos» necesita el identificador de la operación (p. ej. cobro.id)")
    f += [f"nombre de dato no válido: {x}" for x in datos + etiquetas if not NOMBRE.fullmatch(x)]
    f += [f"dato sensible: {x}" for x in datos + etiquetas if sensible(x)]
    if any(x.endswith(".id") for x in etiquetas):
        f.append("una etiqueta de métrica no puede ser un identificador: cada valor crea una serie nueva")
    if not NOMBRE.fullmatch(c.get("metrica", "")):
        f.append("falta «métrica:» (una, de duración, p. ej. cobro.duracion)")
    citados = re.findall(r"CO-\d+", c.get("controles", ""))
    perdidos = [x for x in citados if x not in controles]
    if perdidos:
        f.append(f"cita controles que no existen: {', '.join(perdidos)}")
    faltan = [p for p in DEL_FLUJO if p not in {controles[x]["prueba"] for x in citados if x in controles}]
    if faltan:
        f.append(f"sin control de {' ni de '.join(faltan)}")
    return f


def fallos_arranque(d: dict, f: Path, tipos: set[str]) -> list[str]:
    """El arranque se define una vez: aquí, o en el documento que nombra «Base:»."""
    if d["base"]:
        otro = (f.parent / d["base"].strip("`")).resolve()
        if not otro.is_file() or otro == f.resolve():
            return [f"«Base: {d['base']}» no existe o es este mismo archivo"]
        base = leer(otro.read_text(encoding="utf-8"))
        return [] if base["arranque"] and not base["base"] else [f"«Base: {d['base']}» no define el arranque"]
    a, malos = d["arranque"], []
    if a is None:
        return ["falta la línea **Arranque** (o «Base:» si lo define otro documento)"]
    if not re.fullmatch(r"`?[A-Za-z][\w.-]*`?", a.get("interruptor", "")):
        malos.append("arranque sin «interruptor:» (el nombre de la opción que la apaga)")
    if not tareas_mod.normal(a.get("envio", "")).startswith("lotes"):
        malos.append("el envío debe ser por lotes")
    m = re.match(r"(\d+(?:[.,]\d+)?)\s*%", a.get("presupuesto", ""))
    if not m or not 0 < float(m.group(1).replace(",", ".")) <= MAX_PRESUPUESTO:
        malos.append("«presupuesto:» debe ser un porcentaje del tiempo de respuesta, de 1% como máximo")
    if not d["entornos"]:
        malos.append("falta al menos un **Entorno** con su lenguaje")
    for nombre, c in d["entornos"]:
        faltan = [x for x in ("lenguaje", "version") if not c.get(x)]
        if len(madurez(c.get("estado", ""))) < 2:
            faltan.append("estado (trazas …, métricas …)")
        if not riesgos.fecha(c.get("consultado", "")) or "http" not in c.get("consultado", ""):
            faltan.append("consultado (fecha y enlace a la documentación oficial)")
        if faltan:
            malos.append(f"{nombre}: falta {', '.join(faltan)}")
    faltan = [p for p in DEL_ARRANQUE if p not in tipos]
    if faltan:
        malos.append(f"sin control de prueba: {', '.join(faltan)}")
    return malos


def validar(ruta: Path, borrador: bool = False) -> tuple[list[tuple[bool, str]], list[str]]:
    f = tareas_mod.buscar_control(ruta, "CO")
    if not f:
        return [(False, "no encontré OBSERVABILIDAD.md")], []
    d = leer(f.read_text(encoding="utf-8"))
    spec_f = tareas_mod.buscar_spec(ruta)
    spec = spec_f.read_text(encoding="utf-8") if spec_f else ""
    controles = {c["id"]: c for c in d["controles"]}
    tipos = {c["prueba"] for c in d["controles"]}
    observados = [(n, c) for n, c in d["flujos"] if "sin observar" not in c]
    r: list[tuple[bool, str]] = []
    avisos: list[str] = []

    def anota(malos: list[str], bien: str) -> None:
        r.append((not malos, bien if not malos else " | ".join(malos[:5]) + (f" | … y {len(malos) - 5} más" if len(malos) > 5 else "")))

    if not spec:
        r.append((False, "no encontré el SPEC: el contrato se valida contra él"))
    nombres = {tareas_mod.nombre_corto(n) for n, _ in d["flujos"]}
    del_spec = flujos_spec(spec)
    malos = [f"flujo del spec sin decidir: {t}" for t in del_spec if tareas_mod.nombre_corto(t) not in nombres]
    for n, c in d["flujos"]:
        if "sin observar" in c:
            if len(c["sin observar"]) < 10:
                malos.append(f"{n}: «sin observar:» necesita su motivo")
        elif spec and tareas_mod.nombre_corto(n) not in {tareas_mod.nombre_corto(t) for t in del_spec} and not riesgos.origen_ok(spec, c.get("origen", "")):
            malos.append(f"{n}: no es un flujo del spec y su «origen:» no lleva a nada")
    if not d["flujos"]:
        malos.append("no hay ningún flujo")
    anota(malos, f"{len(d['flujos'])} flujos decididos, {len(observados)} se observan")

    anota([f"id repetido: {x}" for x in riesgos.repetidos([c["id"] for c in d["controles"]])] + [
        f"{c['id']}: {m}" for c in d["controles"] for mal, m in (
            (not c["texto"], "sin texto"), (c["prueba"] not in PRUEBAS, f"«prueba:» debe ser {', '.join(PRUEBAS)}"),
            (not c.get("comprueba"), "falta «comprueba:»"),
            ("evidencia" in c and not riesgos.evidencia_ok(c["evidencia"]), "evidencia sin fecha, comando y resultado: usa verificar")) if mal],
          f"{len(controles)} controles comprobables")
    if observados:
        anota([f"{n}: {m}" for n, c in observados for m in fallos_flujo(c, controles)], "cada flujo tiene pasos, datos, métrica y pruebas")
        malos = fallos_arranque(d, f, tipos)
        if "privacidad" not in tipos:
            malos.append("sin control de prueba: privacidad")
        anota(malos, "arranque definido: interruptor, lotes y presupuesto")
        if len(observados) > MUCHOS_FLUJOS and len(observados) > len(d["flujos"]) / 2:
            avisos.append(f"se observan {len(observados)} de {len(d['flujos'])} flujos: deja solo los críticos o los que haya que seguir")
        avisos += [f"{n}: {len(p)} pasos, puede que no haga falta seguirlo" for n, c in observados
                   if len(p := leer_pasos(c.get("pasos", ""))) < MIN_PASOS]
        avisos += [f"{n} no es estable: {c['estado']}" for n, c in d["entornos"]
                   if any(v not in ("estable", "estables") for v in madurez(c.get("estado", "")).values())]
    matriz = tareas_mod.buscar_control(ruta, "CR")
    if matriz:
        cubiertos = {x for c in d["controles"] for x in re.findall(r"CR-\d+", c.get("cubre", ""))}
        de_aviso = [c["id"] for c in riesgos.leer(matriz.read_text(encoding="utf-8"))["controles"] if c["tipo"] == "operacion"]
        sin = [x for x in de_aviso if x not in cubiertos]
        if sin:
            avisos.append(f"controles de operación de la matriz de riesgo sin alerta aquí: {', '.join(sin)}")
    if not borrador:
        ok = riesgos.firma(d["aprobada"])
        r.append((ok, "aprobada por una persona" if ok else "falta «Aprobada: Nombre, AAAA-MM-DD» (la da el usuario, no el agente)"))
    return r, avisos


def raiz_codigo(ruta: Path) -> Path:
    return next((p.parent for p in (ruta, *ruta.parents) if p.name == ".specfounder"), ruta)


def envio_inmediato(raiz: Path) -> list[str]:
    hallados = []
    for carpeta, subs, archivos in os.walk(raiz):
        subs[:] = [s for s in subs if s not in IGNORAR and not s.startswith(".")]
        for a in archivos:
            f = Path(carpeta) / a
            if (f.suffix not in CODIGO and not a.startswith(".env") and a != "Dockerfile") or f.stat().st_size > 1_000_000:
                continue
            for n, ln in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if INMEDIATO.search(ln) and not ln.lstrip().startswith(("#", "//", "*", "--")):
                    hallados.append(f"{f.relative_to(raiz)}:{n}")
    return hallados


def cerrar(ruta: Path) -> tuple[list[tuple[bool, str]], list[str]]:
    r, avisos = validar(ruta)
    f = tareas_mod.buscar_control(ruta, "CO")
    if not f:
        return r, avisos
    malos = []
    for c in leer(f.read_text(encoding="utf-8"))["controles"]:
        ev = c.get("evidencia", "")
        if not riesgos.evidencia_ok(ev):
            (avisos if c["prueba"] == "alerta" else malos).append(f"{c['id']} ({c['prueba']}) sin evidencia")
        elif c["prueba"] == "impacto" and not re.search(r"\d", ev.partition("→")[2]):
            malos.append(f"{c['id']} (impacto): el resultado debe llevar la medida")
    r.append((not malos, "todas las pruebas tienen evidencia" if not malos else " | ".join(malos)))
    directos = envio_inmediato(raiz_codigo(ruta))
    r.append((not directos, "sin envío inmediato en el código" if not directos
              else f"envío inmediato, frena la operación: {', '.join(directos[:5])}"))
    return r, avisos


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    spec = """# SPEC
## 3. Funcionalidades
### Módulo: Cobros — Prioridad: P1
- Conciliar por la noche
## 4. Flujos
### Flujo: Cobrar una factura
### Flujo: Ver ayuda
## 5. Arquitectura
"""
    doc = """# OBSERVABILIDAD
Aprobada: Ana Pérez, 2027-01-15
<!-- - **CO-9:** ejemplo -->
- **Arranque** · interruptor: `OBSERVABILIDAD_ACTIVA` · envío: lotes · presupuesto: 1% del p95
- **Entorno API** · lenguaje: Rust · versión: 0.31 · estado: trazas beta, métricas estable · consultado: 2027-01-10, https://opentelemetry.io/docs/languages/
- **Cobrar una factura** · pasos: cobro.recibir > cobro.autorizar (externo) > cobro.guardar > cobro.avisar (después) · datos: cobro.id, cobro.estado · métrica: cobro.duracion · etiquetas: cobro.estado · controles: CO-5, CO-6
- **Conciliación nocturna** · origen: S3.Cobros · pasos: conciliacion.leer > conciliacion.cruzar > conciliacion.guardar · datos: conciliacion.id · métrica: conciliacion.duracion · controles: CO-5, CO-6
- **Ver ayuda** · sin observar: texto fijo, no cambia nada
- **CO-1:** Apagada, todo funciona igual · prueba: apagada · comprueba: pruebas en verde y nada enviado
- **CO-2:** Con el destino caído el cobro termina · prueba: destino · comprueba: cobro correcto sin destino
- **CO-3:** Impacto dentro del presupuesto · prueba: impacto · comprueba: p95 con y sin
- **CO-4:** Sin datos sensibles · prueba: privacidad · comprueba: solo salen los datos de la lista
- **CO-5:** Pasos con sus nombres · prueba: pasos · comprueba: la traza trae los pasos en orden
- **CO-6:** El error queda en su paso · prueba: error · comprueba: fallo forzado al autorizar
- **CO-7:** Avisa si falla más del 5 % · prueba: alerta · cubre: CR-3 · comprueba: salta en pruebas
"""
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        s = p / ".specfounder"
        s.mkdir()
        (s / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        f = s / "OBSERVABILIDAD.md"

        def rojos(texto: str, fn=validar, **kw) -> str:
            f.write_text(texto, encoding="utf-8")
            return " | ".join(m for ok, m in fn(p, **kw)[0] if not ok)

        def con(a: str, b: str) -> str:
            assert a in doc, a
            return doc.replace(a, b, 1)

        assert not rojos(doc), rojos(doc)
        assert any("no es estable" in a for a in validar(p)[1])
        rojos(con("trazas beta, métricas estable", "trazas estable, métricas estable; exportador en paquete experimental"))
        assert not any("no es estable" in a for a in validar(p)[1])
        for texto, esperado in (
            (con("trazas beta, métricas estable", "beta"), "falta estado"),
            (con("Ana Pérez", "Claude"), "falta «Aprobada"),
            (con("- **Ver ayuda** · sin observar: texto fijo, no cambia nada\n", ""), "sin decidir: Ver ayuda"),
            (con("texto fijo, no cambia nada", "no"), "necesita su motivo"),
            (con("origen: S3.Cobros", "origen: S3.Nada"), "no lleva a nada"),
            (con("cobro.recibir", "Cobro 123"), "nombre no válido"),
            (con("(externo)", "(lento)"), "marca de paso desconocida"),
            (con("cobro.recibir >", "a.b > a.c > a.d > a.e > a.f > a.g >"), "el máximo es 8"),
            (con("datos: cobro.id, cobro.estado", "datos: cobro.estado"), "identificador de la operación"),
            (con("datos: cobro.id,", "datos: cobro.id, cliente.correo,"), "dato sensible: cliente.correo"),
            (con("etiquetas: cobro.estado", "etiquetas: cobro.id"), "crea una serie nueva"),
            (con("métrica: cobro.duracion · ", ""), "falta «métrica:»"),
            (con("controles: CO-5, CO-6", "controles: CO-5"), "sin control de error"),
            (con("envío: lotes", "envío: inmediato"), "por lotes"),
            (con("1% del p95", "5%"), "1% como máximo"),
            (con("interruptor: `OBSERVABILIDAD_ACTIVA` · ", ""), "sin «interruptor:»"),
            (con(", https://opentelemetry.io/docs/languages/", ""), "consultado (fecha y enlace"),
            (con("prueba: apagada", "prueba: pasos"), "sin control de prueba: apagada"),
            (con("prueba: privacidad", "prueba: error"), "sin control de prueba: privacidad"),
            (con("**CO-7:**", "**CO-6:**"), "id repetido: CO-6"),
            (con("Aprobada:", "Base: ../nada.md\nAprobada:"), "no existe o es este mismo"),
        ):
            assert esperado in rojos(texto), (esperado, rojos(texto))
        assert not rojos(con("Aprobada: Ana Pérez, 2027-01-15\n", ""), borrador=True)
        # Nada que observar: basta con el motivo de cada flujo.
        nada = "Aprobada: Ana Pérez, 2027-01-15\n- **Cobrar una factura** · sin observar: se cobra fuera\n- **Ver ayuda** · sin observar: texto fijo\n"
        assert not rojos(nada) and not rojos(nada, cerrar)

        # Un módulo hereda el arranque de otro documento.
        rojos(doc)
        m = s / "modulos" / "ventas"
        m.mkdir(parents=True)
        (m / "SPEC.draft.md").write_text("## 4. Flujos\n### Flujo: Vender\n", encoding="utf-8")
        hijo = ("Aprobada: Ana Pérez, 2027-01-15\nBase: ../../OBSERVABILIDAD.md\n- **Vender** · pasos: venta.crear > venta.cobrar > venta.guardar · datos: venta.id"
                " · métrica: venta.duracion · controles: CO-1, CO-2\n- **CO-1:** a · prueba: pasos · comprueba: x\n- **CO-2:** b · prueba: error · comprueba: y\n"
                "- **CO-3:** c · prueba: privacidad · comprueba: z\n")
        (m / "OBSERVABILIDAD.md").write_text(hijo, encoding="utf-8")
        assert all(ok for ok, _ in validar(m)[0]), validar(m)
        assert raiz_codigo(m) == p

        # Enlace con la matriz de riesgo: sus controles de operación piden una alerta.
        (s / "RIESGOS.md").write_text("- **CR-3:** a · tipo: operacion\n- **CR-4:** b · tipo: operación\n- **CR-5:** c · tipo: prueba\n", encoding="utf-8")
        assert any(a.endswith("sin alerta aquí: CR-4") for a in validar(p)[1]), validar(p)[1]

        def correr(*args: str) -> tuple[int, str]:
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
                return main(["observabilidad.py", *args]), salida.getvalue()

        assert correr("nada")[0] == 2 and correr("verificar", tmp)[0] == 2 and correr("cerrar", tmp)[0] == 1
        for n in range(1, 7):
            assert correr("verificar", f"CO-{n}", tmp, "--comando", "pytest", "--resultado", "todas las pruebas pasan")[0] == 0
        assert "debe llevar la medida" in correr("cerrar", tmp)[1]
        assert correr("verificar", "CO-3", tmp, "--comando", "bench", "--resultado", "p95 120,0 ms → 120,4 ms")[0] == 0
        assert correr("cerrar", tmp)[0] == 0, correr("cerrar", tmp)[1]
        (p / "src").mkdir()
        for nombre, linea, malo in (("a.py", "p.add_span_processor(SimpleSpanProcessor(x))", True), ("a.go", "trace.WithSyncer(exp)", True),
                                    (".env", "OTEL_PHP_TRACES_PROCESSOR=simple", True), ("b.rs", ".with_batch_exporter(e)", False),
                                    ("c.py", "# SimpleSpanProcessor no se usa", False)):
            g = p / "src" / nombre
            g.write_text(linea + "\n", encoding="utf-8")
            assert bool(envio_inmediato(p)) == malo, nombre
            g.unlink()
        (p / "tests").mkdir()
        (p / "tests" / "t.py").write_text("SimpleSpanProcessor(memoria)\n", encoding="utf-8")
        assert not envio_inmediato(p)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args or args[0] not in ("validar", "verificar", "cerrar"):
        print(__doc__)
        return 2
    cmd, resto = args[0], args[1:]
    comando, resultado = riesgos.opcion(resto, "--comando"), riesgos.opcion(resto, "--resultado")
    borrador = "--borrador" in resto
    ident = next((a for a in resto if re.fullmatch(r"CO-\d+", a)), None)
    ruta = Path(next((a for a in resto if a not in (ident, "--borrador")), ".")).expanduser().resolve()
    if cmd == "verificar":
        if not (ident and comando and resultado):
            print('uso: observabilidad.py verificar CO-n --comando "<cmd>" --resultado "<salida>" [RUTA]', file=sys.stderr)
            return 2
        f = tareas_mod.buscar_control(ruta, "CO")
        error = riesgos.anotar_evidencia(f, ident, comando, resultado) if f else f"no encontré OBSERVABILIDAD.md en {ruta}"
        print(f"✗ {error}" if error else f"{ident} verificado", file=sys.stderr if error else sys.stdout)
        return 1 if error else 0
    r, avisos = cerrar(ruta) if cmd == "cerrar" else validar(ruta, borrador)
    return riesgos.imprimir(r, avisos, "cierre de la observabilidad" if cmd == "cerrar" else "contrato de observabilidad")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
