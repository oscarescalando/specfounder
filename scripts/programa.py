#!/usr/bin/env python3
"""programa.py — proyectos grandes: módulos, dependencias, ediciones y qué cargar en cada sesión (0 tokens).

Estructura (modo programa):
  .specfounder/PROGRAMA.md              lo que vale para todos: visión, ediciones, planes, políticas
  .specfounder/CONTEXT.draft.md, adr/   glosario y decisiones, compartidos
  .specfounder/modulos/<id>/            MODULO.md (contrato) + session.md, journal.md, SPEC.draft.md, TASKS.md

Uso (RUTA = proyecto; por defecto, la carpeta actual):
  programa.py iniciar "Nombre" [RUTA]             crea PROGRAMA.md
  programa.py nuevo ID "Nombre" [--prioridad P1] [--depende a,b?] [--ediciones x,y] [--resumen "…"] [RUTA]
                                                  (b? = opcional: lo usa solo si la edición lo incluye)
  programa.py estado [RUTA]                       avance por módulo, olas y ediciones (y actualiza el índice)
  programa.py siguiente [RUTA]                    qué módulo toca y por qué
  programa.py abrir ID [RUTA]                     prepara la sesión del módulo y lista qué leer
  programa.py cargar ID [RUTA]                    solo la lista de archivos a leer, con su tamaño
  programa.py afecta ID [RUTA]                    a quién alcanza un cambio en ese módulo
  programa.py cambio "Qué cambió" [--modulos a,b] [RUTA]
                                                  marca «por revisar» los módulos ya empezados (todos, o los indicados)
  programa.py revisado ID [RUTA]                  quita la marca cuando el módulo ya refleja el cambio
  programa.py validar [RUTA]                      coherencia entre módulos
  programa.py emitir [ID] [RUTA]                  SDD genérico: copia lo común y el módulo (o todos los cerrados) a docs/spec/ y regenera la página HTML
  programa.py indice [RUTA]                       regenera la tabla de módulos de PROGRAMA.md
  programa.py --self-test

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tareas as tareas_mod  # noqa: E402

PRIORIDADES = ("P1", "P2", "P3")
ESTADOS = ("pendiente", "en curso", "especificado", "en construcción", "construido")
MAX_LINEAS_CONTRATO = 60
MAX_CARGA_KB = 45  # lo que lee una sesión de módulo al abrirse
TOKENS_POR_KB = 600  # medido en español con markdown
REVISAR = "REVISAR.md"  # en la carpeta del módulo: cambios comunes o de contrato que aún no refleja
INICIO = "<!-- modulos:inicio — generado por programa.py indice; no lo edites a mano -->"
FIN = "<!-- modulos:fin -->"


# ---------- lectura ----------

def sin_comentarios(texto: str) -> str:
    return re.sub(r"<!--.*?-->\n?", "", texto, flags=re.DOTALL)


def cabecera(texto: str) -> dict:
    """Frontmatter plano: `clave: valor` y `clave: [a, b]`."""
    m = re.match(r"---\n(.*?)\n---", texto, flags=re.DOTALL)
    datos: dict = {}
    for ln in (m.group(1).splitlines() if m else []):
        c = re.match(r"^(\w+):\s*(.*)$", ln)
        if not c:
            continue
        valor = c.group(2).strip()
        entre_comillas = re.match(r'^"([^"]*)"', valor)
        valor = entre_comillas.group(1) if entre_comillas else re.sub(r"\s+#.*$", "", valor).strip()
        if valor.startswith("[") and valor.endswith("]"):
            datos[c.group(1)] = [x.strip().strip("\"'") for x in valor[1:-1].split(",") if x.strip()]
        else:
            datos[c.group(1)] = valor
    return datos


def apartado(texto: str, titulo: str) -> str:
    m = re.search(rf"^## {titulo}\s*\n(.*?)(?=^## |\Z)", sin_comentarios(texto), flags=re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else ""


def filas(tabla: str) -> list[list[str]]:
    """Filas de datos de una tabla markdown (sin encabezado ni separador ni ejemplos `<…>`)."""
    lineas = [ln.strip() for ln in tabla.splitlines() if ln.strip().startswith("|")]
    celdas = [[c.strip() for c in ln.strip("|").split("|")] for ln in lineas[2:]]
    return [f for f in celdas if f[0] and not f[0].startswith("<")]


def estado_modulo(carpeta: Path) -> str:
    sesion = carpeta / "session.md"
    if not sesion.is_file():
        return "pendiente"
    if cabecera(sesion.read_text(encoding="utf-8")).get("phase") != "emitido":
        return "en curso"
    tasks = carpeta / "TASKS.md"
    texto = tasks.read_text(encoding="utf-8") if tasks.is_file() else ""
    ts = tareas_mod.tareas(texto)
    if ts and all(t["hecha"] for t in ts) and not tareas_mod.sin_leer(texto):
        return "construido"
    return "en construcción" if any(t["hecha"] for t in ts) else "especificado"


def leer_modulo(carpeta: Path) -> dict:
    texto = (carpeta / "MODULO.md").read_text(encoding="utf-8")
    c = cabecera(texto)
    consume = []
    for ln in apartado(texto, "Consume").splitlines():
        m = re.match(r"^-\s+`?([\w-]+)`?:\s+(\*\*.+?\*\*(?:(?:,| y)\s*\*\*.+?\*\*)*)\s*(?:[—–:-]+\s*(.*))?$", ln)
        for que in re.findall(r"\*\*(.+?)\*\*", m.group(2)) if m else []:
            consume.append({"modulo": m.group(1), "que": que.strip(), "para": (m.group(3) or "").strip()})
    expone = [{"que": a.strip().rstrip(":"), "detalle": b.strip()} for a, b in
              re.findall(r"^-\s+\*\*(.+?)\*\*\s*:?\s*(.*)$", apartado(texto, "Expone"), flags=re.MULTILINE)]
    entidades = [e.strip().rstrip(":") for e in re.findall(r"^-\s+\*\*(.+?)\*\*", apartado(texto, "Entidades"), flags=re.MULTILINE)]
    lista = lambda clave: c.get(clave) if isinstance(c.get(clave), list) else []  # noqa: E731
    return {"id": carpeta.name, "id_declarado": c.get("id", ""), "nombre": c.get("nombre") or carpeta.name,
            "prioridad": c.get("prioridad", ""), "ediciones": lista("ediciones") or ["todas"],
            # `id?` = dependencia opcional: se usa si la edición incluye ese módulo; no bloquea ni obliga.
            "depende": [d.rstrip("?") for d in lista("depende_de")],
            "opcional": {d.rstrip("?") for d in lista("depende_de") if d.endswith("?")}, "resumen": apartado(texto, "Resumen"), "expone": expone,
            "consume": consume, "entidades": entidades, "estado": estado_modulo(carpeta),
            "revisar": (carpeta / REVISAR).is_file(),
            "lineas": len(texto.splitlines()), "carpeta": carpeta}


def cargar(ruta: Path) -> dict | None:
    memoria = ruta / ".specfounder"
    f = memoria / "PROGRAMA.md"
    if not f.is_file():
        return None
    texto = f.read_text(encoding="utf-8")
    modulos = [leer_modulo(m.parent) for m in sorted((memoria / "modulos").glob("*/MODULO.md"))]
    return {"nombre": cabecera(texto).get("programa") or ruta.name, "texto": texto, "archivo": f, "memoria": memoria,
            "ediciones": [x[0].strip("*` ") for x in filas(apartado(texto, "Ediciones"))],
            "modulos": {m["id"]: m for m in modulos}}


# ---------- grafo ----------

def olas(modulos: dict) -> list[list[str]]:
    """Módulos por nivel: cada ola solo depende de las anteriores. Vacío si hay un ciclo."""
    nivel: dict[str, int] = {}
    pendientes = dict(modulos)
    while pendientes:
        listos = [i for i, m in pendientes.items() if all(d in nivel for d in m["depende"] if d in modulos)]
        if not listos:
            return []
        actual = {i: 1 + max((nivel[d] for d in modulos[i]["depende"] if d in modulos), default=-1) for i in listos}
        nivel.update(actual)
        for i in listos:
            del pendientes[i]
    salida: list[list[str]] = [[] for _ in range(max(nivel.values(), default=-1) + 1)]
    for i in sorted(nivel, key=lambda x: (modulos[x]["prioridad"], x)):
        salida[nivel[i]].append(i)
    return salida


def usado_por(modulos: dict, ident: str) -> list[str]:
    return sorted(i for i, m in modulos.items() if ident in m["depende"])


def alcanza(modulos: dict, ident: str) -> list[str]:
    """Todos los módulos que dependen de `ident`, directa o indirectamente, de cerca a lejos."""
    vistos, cola = [], usado_por(modulos, ident)
    while cola:
        actual = cola.pop(0)
        if actual not in vistos and actual != ident:
            vistos.append(actual)
            cola += usado_por(modulos, actual)
    return vistos


def ediciones_de(m: dict, todas: list[str]) -> list[str]:
    return list(todas) if "todas" in m["ediciones"] else m["ediciones"]


def obliga_a_otros(mods: dict, ident: str) -> list[str]:
    """A quién menciona el «Expone» de un módulo sin que dependa de él: no leerá ese contrato al trabajar.

    Una línea que cita su política (T-n) no cuenta: la obligación ya está donde todos la leen."""
    lineas = [e["que"] + " " + e["detalle"] for e in mods[ident]["expone"] if not re.search(r"\bT-\d+\b", e["detalle"])]
    texto = f" {tareas_mod.normal(' '.join(lineas))} "
    directos, propios = usado_por(mods, ident), mods[ident]["depende"]
    quienes = [i for i, m in mods.items() if i != ident and i not in directos and i not in propios
               and any(f" {tareas_mod.normal(n)} " in texto for n in (i, m["nombre"]))]
    generica = re.search(r" (cada modulo|todos los modulos|todo modulo|cualquier modulo|los demas modulos|otros modulos) ", texto)
    if generica and len(directos) < len(mods) - 1:
        quienes.insert(0, f"«{generica.group(1).replace('modulo', 'módulo')}»")
    return quienes


def validar(p: dict) -> tuple[list[str], list[str]]:
    """(errores, avisos). Lo que falta en un módulo aún sin especificar es aviso, no error."""
    errores, avisos, sin_empezar, esperan = [], [], [], []  # lo que falta en un módulo pendiente se resume en una línea
    mods, eds = p["modulos"], p["ediciones"]
    if not mods:
        return ["el programa no tiene módulos: crea el primero con `programa.py nuevo`"], []
    duenos: dict[str, list[str]] = {}
    for i, m in mods.items():
        cerrado = m["estado"] not in ("pendiente", "en curso")
        falta = errores if cerrado else avisos if m["estado"] == "en curso" else sin_empezar
        if m["id_declarado"] != i:
            errores.append(f"{i}: el `id` del contrato («{m['id_declarado']}») no coincide con su carpeta")
        if m["prioridad"] not in PRIORIDADES:
            errores.append(f"{i}: prioridad «{m['prioridad']}» (debe ser P1, P2 o P3)")
        if not m["resumen"] or m["resumen"].startswith("<"):
            falta.append(f"{i}: sin resumen")
        if not m["expone"]:
            falta.append(f"{i}: no declara qué expone")
        if m["lineas"] > MAX_LINEAS_CONTRATO:
            avisos.append(f"{i}: contrato de {m['lineas']} líneas (máximo recomendado {MAX_LINEAS_CONTRATO})")
        ajenos = obliga_a_otros(mods, i) if m["estado"] != "pendiente" else []
        if ajenos:
            avisos.append(f"{i}: su «Expone» menciona a {', '.join(ajenos)}, que no leen este contrato. Si les obliga a algo, "
                          f"pásalo a una política T-n de PROGRAMA.md y cítala en esa línea; si lo usan, declara la dependencia en ellos")
        for e in m["ediciones"]:
            if e != "todas" and e not in eds:
                errores.append(f"{i}: la edición «{e}» no está en PROGRAMA.md")
        for e in m["entidades"]:
            duenos.setdefault(tareas_mod.normal(e), []).append(i)
        for d in m["depende"]:
            if d not in mods:
                errores.append(f"{i}: depende de «{d}», que no existe")
                continue
            otro = mods[d]
            opcional = d in m["opcional"]
            if not opcional and m["prioridad"] in PRIORIDADES and otro["prioridad"] in PRIORIDADES and m["prioridad"] < otro["prioridad"]:
                salida = (f"{d} ya depende de {i}, así que hacerla opcional no basta: quita una de las dos" if d in alcanza(mods, i)
                          else f"sube la prioridad de {d}, quita la dependencia o hazla opcional ({d}?)")
                errores.append(f"{i} ({m['prioridad']}) depende de {d} ({otro['prioridad']}): {salida}")
            sin = [] if opcional else [e for e in ediciones_de(m, eds) if e not in ediciones_de(otro, eds)]
            if sin:
                nota = "" if d in alcanza(mods, i) else f" (si puede funcionar sin él, decláralo opcional: {d}?)"
                errores.append(f"{i} está en {', '.join(sin)}, pero {d}, del que depende, no{nota}")
            if not any(c["modulo"] == d for c in m["consume"]):
                falta.append(f"{i}: depende de {d} pero no dice qué consume de él")
        for c in m["consume"]:
            otro = mods.get(c["modulo"])
            if c["modulo"] not in m["depende"]:
                errores.append(f"{i}: consume de «{c['modulo']}» sin declararlo en depende_de")
            elif otro and tareas_mod.normal(c["que"]) not in [tareas_mod.normal(x["que"]) for x in otro["expone"]]:
                if otro["estado"] == "pendiente":
                    esperan.append(f"{c['modulo']} («{c['que']}», para {i})")
                else:
                    (avisos if otro["estado"] == "en curso" else errores).append(f"{i}: consume «{c['que']}», que {c['modulo']} no expone")
    for e, quienes in sorted(duenos.items()):
        if len(quienes) > 1:
            errores.append(f"la entidad «{e}» tiene {len(quienes)} dueños: {', '.join(quienes)}")
    vuelta = tareas_mod.ciclo({i: m["depende"] for i, m in mods.items()})
    if vuelta:
        errores.append(f"dependencia circular: {' → '.join(vuelta)}. Deja solo un sentido: uno expone la operación y el otro la usa")
    por_revisar = [i for i, m in mods.items() if m["revisar"]]
    if por_revisar:
        avisos.append(f"por revisar tras un cambio: {', '.join(por_revisar)} (motivo en su {REVISAR}; al terminar, `programa.py revisado <id>`)")
    if esperan:
        avisos.append(f"normal por ahora, módulos sin empezar de los que ya se espera algo: {', '.join(esperan)}; `abrir` lo recordará")
    if sin_empezar:
        cuantos = len({x.split(":", 1)[0] for x in sin_empezar})
        avisos.append(f"{cuantos} módulos pendientes con el contrato por completar (se completa en la sesión de cada uno)")
    return errores, avisos


def siguiente(p: dict) -> tuple[str, str]:
    mods = p["modulos"]
    en_curso = sorted((i for i, m in mods.items() if m["estado"] == "en curso"), key=lambda i: (mods[i]["prioridad"], i))
    if en_curso:
        return en_curso[0], "ya está en curso"
    revisar = sorted((i for i, m in mods.items() if m["revisar"]), key=lambda i: (mods[i]["prioridad"], i))
    if revisar:
        return revisar[0], f"cambió algo que le afecta (ver su {REVISAR})"
    hechos = {i for i, m in mods.items() if m["estado"] not in ("pendiente", "en curso")}
    libres = [i for i, m in mods.items() if i not in hechos and all(d in hechos for d in m["depende"] if d in mods and d not in m["opcional"])]
    if not libres:
        return "", "todos los módulos están especificados" if len(hechos) == len(mods) else "hay una dependencia circular"
    elegido = min(libres, key=lambda i: (mods[i]["prioridad"], -len(alcanza(mods, i)), i))
    return elegido, f"{mods[elegido]['prioridad']}, con sus dependencias especificadas; de él dependen {len(alcanza(mods, elegido))} módulos"


# ---------- salidas ----------

def a_leer(p: dict, ident: str) -> list[Path]:
    m = p["modulos"][ident]
    rutas = [p["archivo"], p["memoria"] / "CONTEXT.draft.md", m["carpeta"] / "session.md", m["carpeta"] / "MODULO.md", m["carpeta"] / REVISAR]
    rutas += [p["modulos"][d]["carpeta"] / "MODULO.md" for d in m["depende"] if d in p["modulos"]]
    return [r for r in rutas if r.is_file()]


def imprimir_carga(p: dict, ident: str) -> None:
    kb = lambda r: r.stat().st_size / 1024  # noqa: E731
    raiz, rutas = p["memoria"].parent, a_leer(p, ident)
    todo = sum(kb(f) for f in p["memoria"].rglob("*.md"))
    carga = sum(kb(r) for r in rutas)
    print(f"LEE solo esto para «{p['modulos'][ident]['nombre']}» ({carga:.0f} KB, unos {carga * TOKENS_POR_KB / 1000:.0f}k tokens, de {todo:.0f} KB del programa):")
    for r in rutas:
        print(f"- {r.relative_to(raiz)} ({kb(r):.1f} KB)")
    print("No abras el SPEC ni el journal de otros módulos: su contrato (MODULO.md) es lo que cuenta.")
    if carga > MAX_CARGA_KB:
        gordo = max(rutas, key=kb)
        print(f"Aviso: pasa de {MAX_CARGA_KB} KB. Acorta {gordo.relative_to(raiz)} ({kb(gordo):.0f} KB) o divide el módulo.")
    mods = p["modulos"]
    piden = [f"- {i}: {c['que']}{' — ' + c['para'] if c['para'] else ''}" for i, m in mods.items() for c in m["consume"] if c["modulo"] == ident]
    if piden:
        print("Otros módulos ya cuentan con que ofrezca:\n" + "\n".join(piden))
    faltan = [d for d in mods[ident]["depende"] if d in mods and mods[d]["estado"] in ("pendiente", "en curso")]
    if faltan:
        print(f"Aviso: depende de {', '.join(faltan)}, aún sin especificar. Se puede seguir; al cerrarlos, comprueba que encajan con este.")


def tabla_modulos(p: dict) -> str:
    if not p["modulos"]:
        return "_(todavía sin módulos)_"
    s = ["| Módulo | Nombre | Prioridad | Estado | Ediciones | Depende de |", "|---|---|---|---|---|---|"]
    orden = [i for ola in olas(p["modulos"]) for i in ola] or sorted(p["modulos"])
    for i in orden:
        m = p["modulos"][i]
        s.append(f"| {i} | {m['nombre']} | {m['prioridad']} | {m['estado']}{' · por revisar' * m['revisar']} | {', '.join(m['ediciones'])} | {', '.join(d + '?' * (d in m['opcional']) for d in m['depende']) or '—'} |")
    return "\n".join(s)


def escribir_indice(p: dict) -> bool:
    patron = re.compile(r"<!-- modulos:inicio.*?-->.*?<!-- modulos:fin -->", re.DOTALL)
    bloque = f"{INICIO}\n{tabla_modulos(p)}\n{FIN}"
    if not patron.search(p["texto"]):
        return False
    p["archivo"].write_text(patron.sub(lambda _: bloque, p["texto"], count=1), encoding="utf-8")
    return True


def imprimir_estado(p: dict) -> None:
    mods = p["modulos"]
    print(f"PROGRAMA «{p['nombre']}» — {len(mods)} módulos: " +
          (" · ".join(f"{sum(m['estado'] == e for m in mods.values())} {e}" for e in ESTADOS
                      if any(m["estado"] == e for m in mods.values())) or "ninguno todavía"))
    for n, ola in enumerate(olas(mods), 1):
        print(f"Ola {n}: " + ", ".join(f"{i} ({mods[i]['prioridad']}, {mods[i]['estado']}{', por revisar' * mods[i]['revisar']})" for i in ola))
    for e in p["ediciones"]:
        fuera = [i for i, m in mods.items() if e not in ediciones_de(m, p["ediciones"])]
        print(f"Edición {e}: {len(mods) - len(fuera)} de {len(mods)} módulos" + (f" (sin {', '.join(fuera)})" if fuera else ""))
    if mods:
        ident, porque = siguiente(p)
        print(f"Siguiente: {ident} — {porque}" if ident else f"Siguiente: ninguno — {porque}")
        print("Los módulos de una misma ola no dependen entre sí: pueden llevarlos personas distintas a la vez.")


def crear_modulo(p: dict, ident: str, nombre: str, opciones: dict) -> str:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ident):
        return f"id «{ident}» no válido: minúsculas, números y guiones"
    if ident in p["modulos"]:
        return f"el módulo «{ident}» ya existe"
    if opciones["prioridad"] not in PRIORIDADES:
        return "--prioridad debe ser P1, P2 o P3"
    texto = tareas_mod.rellenar(
        plantilla_cruda("modulo.template.md", p["memoria"].parent),
        {"slug": ident, "nombre": nombre.replace('"', "'"), "prioridad": opciones["prioridad"],
         "resumen": opciones["resumen"] or "<qué hace este módulo, para una persona no técnica>"})
    texto = texto.replace("depende_de: []", f"depende_de: [{', '.join(tareas_mod.separar(opciones['depende']))}]", 1)
    texto = texto.replace("ediciones: [todas]", f"ediciones: [{', '.join(tareas_mod.separar(opciones['ediciones'])) or 'todas'}]", 1)
    carpeta = p["memoria"] / "modulos" / ident
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "MODULO.md").write_text(texto, encoding="utf-8")
    return ""


def anotar_cambio(p: dict, que: str, ids: list[str]) -> list[str]:
    """Deja el cambio en el REVISAR.md de cada módulo ya empezado; los pendientes lo leerán al abrirse."""
    marcados = [i for i in (ids or sorted(p["modulos"])) if p["modulos"][i]["estado"] != "pendiente"]
    for i in marcados:
        f = p["modulos"][i]["carpeta"] / REVISAR
        previo = f.read_text(encoding="utf-8") if f.is_file() else "# Por revisar\n\n"
        f.write_text(f"{previo}- {datetime.now(timezone.utc):%Y-%m-%d} · {que}\n", encoding="utf-8")
    return marcados


def emitir(p: dict, ident: str) -> tuple[list[str], str]:
    """(rutas escritas, error). En SDD genérico la emisión es una copia: no gasta modelo."""
    raiz, memoria, mods = p["memoria"].parent, p["memoria"], p["modulos"]
    sesion = memoria / "session.md"
    metodo = cabecera(sesion.read_text(encoding="utf-8")).get("methodology") if sesion.is_file() else ""
    if metodo and metodo != "generic-sdd":
        return [], f"la metodología es {metodo}: esa emisión la hace el sub-agente sf-emitter"
    listos = [i for i, m in mods.items() if m["estado"] not in ("pendiente", "en curso") and not m["revisar"]]
    if ident and ident not in listos:
        return [], f"{ident} está {'por revisar' if mods[ident]['revisar'] else mods[ident]['estado']}: ciérralo antes de emitirlo"
    destino = raiz / "docs" / "spec"
    copias = [(p["archivo"], destino / "PROGRAMA.md"), (memoria / "CONTEXT.draft.md", raiz / "CONTEXT.md")]
    copias += [(a, raiz / "docs" / "adr" / a.name) for a in sorted((memoria / "adr").glob("*.md"))]
    for i in [ident] if ident else listos:
        copias += [(mods[i]["carpeta"] / "SPEC.draft.md", destino / i / "SPEC.md"), (mods[i]["carpeta"] / "MODULO.md", destino / i / "CONTRATO.md")]
    copias = [(a, b) for a, b in copias if a.is_file()]
    if not (destino / "PROGRAMA.md").is_file():  # primera emisión: lo que ya haya ahí no es nuestro
        ajenos = [str(b.relative_to(raiz)) for _, b in copias if b.is_file()]
        if ajenos:
            return [], f"ya existe {', '.join(ajenos)} y no lo creó SpecFounder: intégralo en .specfounder/ o muévelo, y repite"
    for origen, final in copias:
        final.parent.mkdir(parents=True, exist_ok=True)
        final.write_text(sin_comentarios(origen.read_text(encoding="utf-8")), encoding="utf-8")
    return [str(b.relative_to(raiz)) for _, b in copias], ""


def pagina_html(ruta: Path) -> str:
    """Regenera docs/especificacion.html para que nunca quede por detrás de lo emitido. No pisa una página ajena."""
    import spec_html  # aquí y no arriba: spec_html importa este módulo
    final = ruta / "docs" / "especificacion.html"
    if final.is_file() and "a partir de los archivos del proyecto." not in final.read_text(encoding="utf-8", errors="replace"):
        return "docs/especificacion.html no la generó SpecFounder: sin tocar"
    final.parent.mkdir(parents=True, exist_ok=True)
    final.write_text(spec_html.construir(ruta, datetime.now().date().isoformat()), encoding="utf-8")
    return "docs/especificacion.html"


def plantilla_cruda(nombre: str, ruta: Path) -> str:
    """Con sus comentarios: aquí son la ayuda de quien rellena el archivo."""
    return tareas_mod.ruta_plantilla(nombre, ruta).read_text(encoding="utf-8")


def terminos(glosario: str) -> int:
    """Términos definidos en un glosario: sueltos, en viñetas o en tabla, siempre en **negrita**."""
    return len(re.findall(r"^(?:[ \t]*[-*][ \t]+|\|[ \t]*)?\*\*[^\[*\n][^*\n]*\*\*", sin_comentarios(glosario), flags=re.MULTILINE))


def cuentas(memoria: Path) -> dict:
    """Términos del glosario y ADR que hay en disco; si el archivo o la carpeta no están, esa cuenta no sale."""
    glosario, adr = memoria / "CONTEXT.draft.md", memoria / "adr"
    r = {}
    if glosario.is_file():
        r["glossary_terms"] = terminos(glosario.read_text(encoding="utf-8"))
    if adr.is_dir():
        r["adr_count"] = len(list(adr.glob("*.md")))
    return r


def abrir(p: dict, ident: str) -> None:
    """Crea el cursor y el journal del módulo si faltan; hereda metodología y dominio de la sesión del programa."""
    m, ruta = p["modulos"][ident], p["memoria"].parent
    sesion = m["carpeta"] / "session.md"
    if not sesion.is_file():
        raiz_f = p["memoria"] / "session.md"
        raiz = cabecera(raiz_f.read_text(encoding="utf-8")) if raiz_f.is_file() else {}
        ahora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        valores = {"spec_founder_version": raiz.get("spec_founder_version", ""), "session_id": f"{ahora[:10]}-{ident}",
                   "created_at": ahora, "updated_at": ahora, "domain": raiz.get("domain") or "software",
                   "methodology": raiz.get("methodology") or "generic-sdd", "project_mode": raiz.get("project_mode") or "nuevo",
                   "project_name": f"{p['nombre']} · {m['nombre']}", "project_root": ".",
                   "scope": "modulo", "phase": "entrevista", "vision_mode": "derivada"}
        texto = plantilla_cruda("session.template.md", ruta)
        for clave, valor in valores.items():
            texto = re.sub(rf'^{clave}: "[^"]*"', lambda _, c=clave, v=valor: f'{c}: "{v}"', texto, count=1, flags=re.MULTILINE)
        for clave, n in cuentas(p["memoria"]).items():
            texto = re.sub(rf"^{clave}: 0", f"{clave}: {n}", texto, count=1, flags=re.MULTILINE)
        texto = re.sub(r"^current_section: 0", "current_section: 1", texto, count=1, flags=re.MULTILINE)
        texto = re.sub(r'^current_question_id: ""', 'current_question_id: "S1.LOTE"', texto, count=1, flags=re.MULTILINE)
        texto = texto.replace("<nombre del proyecto>", f"{p['nombre']} · {m['nombre']}")
        texto = re.sub(r"^> \(Pregunta exacta.*$", "> S1.LOTE: presentar lo que PROGRAMA.md y este MODULO.md ya responden (confirmado si no se corrige) y, en el mismo turno, la primera ronda sobre lo que falta.",
                       texto, count=1, flags=re.MULTILINE)
        sesion.write_text(texto, encoding="utf-8")
        diario = m["carpeta"] / "journal.md"
        if not diario.is_file():
            cab = plantilla_cruda("journal.template.md", ruta).replace("<nombre del proyecto>", f"{p['nombre']} · {m['nombre']}")
            diario.write_text(f"{cab.rstrip()}\n\n- {ahora} · SEL · módulo {ident} abierto (hereda del programa)\n", encoding="utf-8")


def self_test() -> int:
    import contextlib
    import io
    import shutil
    import tempfile

    def correr(*args: str) -> tuple[int, str]:
        s = io.StringIO()
        with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
            codigo = main(["programa.py", *args])
        return codigo, s.getvalue()

    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d)
        assert correr("estado", d)[0] == 1 and correr("nada")[0] == 2 and correr("abrir")[0] == 2
        assert correr("iniciar", "Factura Fácil", d)[0] == 0 and correr("iniciar", "Otro", d)[0] == 1
        f = ruta / ".specfounder" / "PROGRAMA.md"
        f.write_text(f.read_text(encoding="utf-8").replace(
            "| Edición | Para quién | Qué la distingue |\n|---|---|---|",
            "| Edición | Para quién | Qué la distingue |\n|---|---|---|\n| Básica | autónomos | facturar |\n| Pro | pymes | todo |"), encoding="utf-8")
        assert correr("validar", d)[0] == 1, "sin módulos no hay programa que validar"
        assert correr("nuevo", "clientes", "Clientes", "--resumen", "Agenda de clientes.", d)[0] == 0
        assert correr("nuevo", "clientes", "Otra vez", d)[0] == 1 and correr("nuevo", "Mal Id", "x", d)[0] == 1
        assert correr("nuevo", "facturas", "Facturas", "--depende", "clientes", "--resumen", "Emite facturas.", d)[0] == 0
        assert correr("nuevo", "informes", "Informes", "--prioridad", "P2", "--depende", "facturas", "--ediciones", "Pro", d)[0] == 0
        p = cargar(ruta)
        assert p and p["ediciones"] == ["Básica", "Pro"] and olas(p["modulos"]) == [["clientes"], ["facturas"], ["informes"]], p
        assert siguiente(p)[0] == "clientes" and alcanza(p["modulos"], "clientes") == ["facturas", "informes"]
        assert correr("validar", d)[0] == 0, correr("validar", d)
        assert "| facturas | Facturas | P1 | pendiente | todas | clientes |" in f.read_text(encoding="utf-8")

        assert cuentas(f.parent) == {}
        (f.parent / "adr").mkdir()
        for glosario, n in (("**Caja**:\nx\n_Evitar_: **Till**\n\n**[Término]**:\n", 1), ("- **Caja**: x\n  * **Turno**: y\n- sin negrita\n", 2),
                            ("| Término | Qué es |\n|---|---|\n| **Caja** | un **x** |\n|**Turno**| y |\n", 2), ("<!--\n**Caja**: x\n-->\n", 0)):
            (f.parent / "CONTEXT.draft.md").write_text(glosario, encoding="utf-8")
            assert cuentas(f.parent) == {"glossary_terms": n, "adr_count": 0}, (glosario, cuentas(f.parent))
        (f.parent / "CONTEXT.draft.md").unlink()
        (f.parent / "adr").rmdir()

        cod, salida = correr("abrir", "facturas", d)
        assert cod == 0 and "clientes/MODULO.md" in salida and "informes" not in salida, salida
        sesion = ruta / ".specfounder" / "modulos" / "facturas" / "session.md"
        c = cabecera(sesion.read_text(encoding="utf-8"))
        assert c["phase"] == "entrevista" and c["current_question_id"] == "S1.LOTE" and c["project_name"] == "Factura Fácil · Facturas", c
        marca = sesion.read_text(encoding="utf-8").replace("S1.LOTE", "S3.R1")
        sesion.write_text(marca, encoding="utf-8")
        assert correr("abrir", "facturas", d)[0] == 0 and sesion.read_text(encoding="utf-8") == marca, "abrir no pisa una sesión viva"
        assert siguiente(cargar(ruta))[0] == "facturas" and correr("abrir", "nada", d)[0] == 1

        sesion.write_text(marca.replace('phase: "entrevista"', 'phase: "emitido"'), encoding="utf-8")
        assert "facturas: no declara qué expone" in correr("validar", d)[1] and correr("validar", d)[0] == 1
        hecha = "- [x] TG-1 · a · cubre S3.X · prueba: SC-1\n"
        for tasks, estado in ((hecha + "- [ ] TG-2: b\n", "en construcción"), (hecha, "construido")):
            (sesion.parent / "TASKS.md").write_text(tasks, encoding="utf-8")
            assert estado_modulo(sesion.parent) == estado, "con una tarea sin leer, el módulo no está construido"

        def modulo(ident: str, **cambios: str) -> None:
            mf = ruta / ".specfounder" / "modulos" / ident / "MODULO.md"
            t = mf.read_text(encoding="utf-8")
            for clave, valor in cambios.items():
                if clave.startswith("en_"):
                    t = t.replace(f"## {clave[3:].capitalize()}\n", f"## {clave[3:].capitalize()}\n{valor}\n", 1)
                else:
                    t = re.sub(rf"^{clave}:.*$", f"{clave}: {valor}", t, count=1, flags=re.MULTILINE)
            mf.write_text(t, encoding="utf-8")

        modulo("facturas", en_expone="- **Emitir factura**: la numera", en_consume="- clientes: **Consultar cliente** — datos fiscales", en_entidades="- **Factura**")
        cod, salida = correr("validar", d)
        assert cod == 0 and "normal por ahora" in salida and "clientes («Consultar cliente», para facturas)" in salida, salida
        salida = correr("cargar", "clientes", d)[1]
        assert "ya cuentan con que ofrezca:\n- facturas: Consultar cliente — datos fiscales" in salida and "Aviso" not in salida, salida
        assert "Aviso: depende de clientes, aún sin especificar" in correr("cargar", "facturas", d)[1]
        # un contrato no puede obligar a quien no lo lee: informes no depende de clientes
        assert "no leen este contrato" not in salida, salida
        assert c["project_root"] == ".", "la ruta del equipo no se guarda: session.md puede ir a git"
        previo = f.parent / "modulos" / "facturas" / "MODULO.md"
        guardado = previo.read_text(encoding="utf-8")
        modulo("facturas", en_expone="- **Borrar datos**: cada módulo borra los suyos; clientes también")
        assert "no leen este contrato" in correr("validar", d)[1] and "menciona a «cada módulo», que" in correr("validar", d)[1], correr("validar", d)
        previo.write_text(guardado, encoding="utf-8")
        modulo("facturas", en_expone="- **Borrar datos**: cada módulo borra los suyos (T-3)")
        assert "no leen este contrato" not in correr("validar", d)[1], "si cita su política, ya está resuelto"

        modulo("facturas", en_consume="- clientes: **Consultar cliente**, **Buscar** y **Archivar** — datos")
        assert [c["que"] for c in cargar(ruta)["modulos"]["facturas"]["consume"]][:3] == ["Consultar cliente", "Buscar", "Archivar"]

        # emisión en SDD genérico: solo lo cerrado, sin las ayudas de las plantillas y sin pisar archivos ajenos
        (previo.parent / "SPEC.draft.md").write_text("# SPEC\n<!-- ayuda -->\nTexto\n", encoding="utf-8")
        (ruta / ".specfounder" / "CONTEXT.draft.md").write_text("# Glosario\n", encoding="utf-8")
        (ruta / "CONTEXT.md").write_text("de otro\n", encoding="utf-8")
        assert correr("emitir", d)[0] == 1 and (ruta / "CONTEXT.md").read_text(encoding="utf-8") == "de otro\n"
        (ruta / "CONTEXT.md").unlink()
        assert correr("emitir", "clientes", d)[0] == 1 and correr("emitir", "fantasma", d)[0] == 1
        assert correr("emitir", "facturas", d)[0] == 0 and correr("emitir", d)[0] == 0
        web = ruta / "docs" / "especificacion.html"
        assert "Facturas" in web.read_text(encoding="utf-8"), "emitir deja la página al día"
        web.write_text("ajena", encoding="utf-8")
        assert "sin tocar" in correr("emitir", d)[1] and web.read_text(encoding="utf-8") == "ajena"
        assert (ruta / "docs" / "spec" / "facturas" / "SPEC.md").read_text(encoding="utf-8") == "# SPEC\nTexto\n"
        assert "| facturas |" in (ruta / "docs" / "spec" / "PROGRAMA.md").read_text(encoding="utf-8") and not (ruta / "docs" / "spec" / "clientes").exists()

        assert correr("nuevo", "caja", "Caja", "--prioridad", "P2", d)[0] == 0
        modulo("facturas", en_expone="- **Cierre**: informes y caja lo apuntan")
        assert "menciona a caja, que" in correr("validar", d)[1], "informes depende de facturas: sí lo lee"
        shutil.rmtree(f.parent / "modulos" / "caja")
        previo.write_text(guardado, encoding="utf-8")

        modulo("clientes", en_entidades="- **factura**", depende_de="[informes, fantasma]", ediciones="[Básica, Oro]")
        cod, salida = correr("validar", d)
        for esperado in ("«factura» tiene 2 dueños", "«fantasma», que no existe", "dependencia circular", "(P1) depende de informes (P2)",
                         "«Oro» no está", "facturas está en Pro, pero clientes", "clientes está en Básica, Oro, pero informes"):
            assert esperado in salida, (esperado, salida)
        assert cod == 1 and olas(cargar(ruta)["modulos"]) == []

        # opcional: un P1 de todas las ediciones puede usar un P2 que solo está en Pro
        modulo("clientes", depende_de="[]", ediciones="[todas]")
        assert correr("nuevo", "existencias", "Existencias", "--prioridad", "P2", "--ediciones", "Pro", d)[0] == 0
        modulo("facturas", depende_de="[clientes, existencias]")
        salida = correr("validar", d)[1]
        assert "facturas está en Básica, pero existencias" in salida and "depende de existencias (P2)" in salida, salida
        modulo("facturas", depende_de="[clientes, existencias?]")
        salida = correr("validar", d)[1]
        assert "pero existencias" not in salida and "(P2): sube" not in salida, salida
        assert "| clientes, existencias? |" in (correr("indice", d)[1] and f.read_text(encoding="utf-8"))
        assert "existencias/MODULO.md" in correr("cargar", "facturas", d)[1]
        assert "Edición Básica: 3 de 4 módulos (sin" not in correr("estado", d)[1] and "Edición Básica: 2 de 4" in correr("estado", d)[1]

        # un cambio común alcanza a los módulos empezados y no a los pendientes; se quita al revisarlo
        cod, salida = correr("cambio", "Plan nuevo: Arranque", d)
        assert cod == 0 and "facturas" in salida and "clientes" not in salida, salida
        assert siguiente(cargar(ruta))[0] == "facturas" and "facturas/REVISAR.md" in correr("cargar", "facturas", d)[1]
        assert "construido · por revisar" in f.read_text(encoding="utf-8") and "por revisar tras un cambio: facturas" in correr("validar", d)[1]
        assert correr("cambio", "x", "--modulos", "fantasma", d)[0] == 1
        assert correr("revisado", "facturas", d)[0] == 0 and "por revisar" not in f.read_text(encoding="utf-8")

        # si ya hay vuelta, no se propone la salida opcional, que no la arregla
        modulo("existencias", depende_de="[facturas]")
        modulo("facturas", depende_de="[clientes, existencias]")
        salida = correr("validar", d)[1]
        assert "hacerla opcional no basta" in salida and "existencias?" not in salida and "Deja solo un sentido" in salida, salida
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    posicionales = {"iniciar": 1, "nuevo": 2, "abrir": 1, "cargar": 1, "afecta": 1, "cambio": 1, "revisado": 1, "estado": 0, "siguiente": 0, "validar": 0, "indice": 0, "emitir": 0}
    if not args or args[0] not in posicionales:
        print(__doc__)
        return 0 if args and args[0] in ("--help", "-h") else 2
    cmd, resto = args[0], args[1:]
    opciones = {"prioridad": "P1", "depende": "", "ediciones": "", "resumen": "", "modulos": ""}
    for clave in opciones:
        if f"--{clave}" in resto:
            i = resto.index(f"--{clave}")
            if i + 1 >= len(resto):
                print(f"✗ falta el valor de --{clave}", file=sys.stderr)
                return 2
            opciones[clave] = resto[i + 1]
            resto = resto[:i] + resto[i + 2:]
    n = posicionales[cmd]
    if cmd == "emitir" and resto and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", resto[0]) and (len(resto) == 2 or not Path(resto[0]).is_dir()):
        n = 1  # el ID es opcional
    if len(resto) < n or len(resto) > n + 1 or any(x.startswith("--") for x in resto):
        print(f"✗ argumentos incorrectos para «{cmd}»\n{__doc__}", file=sys.stderr)
        return 2
    ruta = Path(resto[n] if len(resto) > n else ".").expanduser().resolve()
    if cmd == "iniciar":
        f = ruta / ".specfounder" / "PROGRAMA.md"
        if f.exists():
            print(f"✗ ya existe {f}", file=sys.stderr)
            return 1
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(tareas_mod.rellenar(plantilla_cruda("programa.template.md", ruta), {"nombre": resto[0].replace('"', "'")}), encoding="utf-8")
        print(f"creado {f}")
        return 0
    p = cargar(ruta)
    if not p:
        print(f"✗ {ruta} no tiene .specfounder/PROGRAMA.md: no es un programa (créalo con `programa.py iniciar`)", file=sys.stderr)
        return 1
    if cmd == "nuevo":
        error = crear_modulo(p, resto[0], resto[1], opciones)
        if error:
            print(f"✗ {error}", file=sys.stderr)
            return 1
        escribir_indice(cargar(ruta))
        print(f"creado .specfounder/modulos/{resto[0]}/MODULO.md")
        return 0
    if cmd == "cambio":
        ids = tareas_mod.separar(opciones["modulos"])
        ajenos = [i for i in ids if i not in p["modulos"]]
        if ajenos:
            print(f"✗ no existe: {', '.join(ajenos)}", file=sys.stderr)
            return 1
        marcados = anotar_cambio(p, resto[0], ids)
        escribir_indice(cargar(ruta))
        print(f"por revisar: {', '.join(marcados) or 'ninguno (los módulos pendientes ya leerán el cambio al abrirse)'}")
        return 0
    if n and resto[0] not in p["modulos"]:
        print(f"✗ no existe el módulo «{resto[0]}» (hay: {', '.join(p['modulos']) or 'ninguno'})", file=sys.stderr)
        return 1
    if cmd == "estado":
        escribir_indice(p)
        imprimir_estado(p)
    elif cmd == "siguiente":
        ident, porque = siguiente(p)
        print(f"{ident} — {porque}" if ident else porque)
    elif cmd in ("abrir", "cargar"):
        if cmd == "abrir":
            abrir(p, resto[0])
            p = cargar(ruta)
            escribir_indice(p)
        imprimir_carga(p, resto[0])
    elif cmd == "afecta":
        directos, todos = usado_por(p["modulos"], resto[0]), alcanza(p["modulos"], resto[0])
        print(f"Un cambio en {resto[0]} alcanza a {len(todos)} módulos" + (":" if todos else "."))
        for i in todos:
            usa = [c["que"] for c in p["modulos"][i]["consume"] if c["modulo"] == resto[0]]
            print(f"- {i} ({'directo' if i in directos else 'indirecto'}{', usa ' + ', '.join(usa) if usa else ''})")
    elif cmd == "revisado":
        (p["modulos"][resto[0]]["carpeta"] / REVISAR).unlink(missing_ok=True)
        escribir_indice(cargar(ruta))
        print(f"{resto[0]}: revisado")
    elif cmd == "emitir":
        escribir_indice(p)
        rutas, error = emitir(cargar(ruta), resto[0] if n else "")
        if error:
            print(f"✗ {error}", file=sys.stderr)
            return 1
        print("EMIT: " + " · ".join([*rutas, pagina_html(ruta)]))
    elif cmd == "indice":
        if not escribir_indice(p):
            print("✗ PROGRAMA.md no tiene el bloque modulos:inicio/fin", file=sys.stderr)
            return 1
        print("índice de módulos actualizado")
    elif cmd == "validar":
        errores, avisos = validar(p)
        for e in errores:
            print(f"✗ {e}")
        for a in avisos:
            print(f"· aviso: {a}")
        print(f"FAIL: programa ({len(errores)} errores, {len(avisos)} avisos)" if errores
              else f"PASS: programa ({len(p['modulos'])} módulos, {len(avisos)} avisos)")
        return 1 if errores else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
