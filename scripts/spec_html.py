#!/usr/bin/env python3
"""spec_html.py — documentación HTML del spec para personas (0 tokens, un solo archivo, sin internet).

Lee lo que ya existe (PROGRAMA.md, contratos, SPEC, glosario, ADRs, TASKS) y lo presenta con el mapa
de relaciones entre módulos. No inventa ni resume: si algo no se entiende en la página, se corrige
en su archivo de origen y se vuelve a generar.

Uso:
  spec_html.py [RUTA] [--salida ARCHIVO]     por defecto, <RUTA>/docs/especificacion.html
  spec_html.py --self-test

Con PROGRAMA.md documenta todos los módulos; sin él, el SPEC único del proyecto.
Exit 0 bien · 1 no hay nada que documentar · 2 uso incorrecto.
"""
from __future__ import annotations

import html
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import programa as programa_mod  # noqa: E402
import tareas as tareas_mod  # noqa: E402

ICONO = {"pendiente": "○", "en curso": "◐", "especificado": "●", "en construcción": "◧", "construido": "✓"}
ANCHO, ALTO, HUECO_X, HUECO_Y, MARGEN = 188, 46, 92, 18, 14


# ---------- markdown → html (el subconjunto que usan las plantillas) ----------

def en_linea(texto: str) -> str:
    codigos: list[str] = []

    def guardar(m: re.Match) -> str:
        codigos.append(m.group(1))
        return f"\x00{len(codigos) - 1}\x00"

    t = html.escape(re.sub(r"`([^`]+)`", guardar, texto.replace("\x00", "")), quote=True)

    def enlace(m: re.Match) -> str:
        etiqueta, destino = m.group(1), m.group(2)
        return f'<a href="{destino}">{etiqueta}</a>' if re.match(r"(https?://|#)", destino) else etiqueta

    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", enlace, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<!\w)_([^_\s][^_]*?)_(?!\w)", r"<em>\1</em>", t)
    return re.sub("\x00(\\d+)\x00", lambda m: f"<code>{html.escape(codigos[int(m.group(1))])}</code>", t)


def lista_html(lineas: list[str]) -> str:
    """Lista con anidación por sangría. Cada línea ya casa con el patrón de ítem."""
    salida, pila = [], []
    for ln in lineas:
        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", ln)
        if not m:
            salida.append(" " + en_linea(ln.strip()))
            continue
        nivel, tipo = len(m.group(1).expandtabs(4)), "ol" if m.group(2)[0].isdigit() else "ul"
        while pila and nivel < pila[-1][0]:
            salida.append(f"</li></{pila.pop()[1]}>")
        if pila and nivel == pila[-1][0] and tipo != pila[-1][1]:
            salida.append(f"</li></{pila.pop()[1]}>")
        if pila and nivel == pila[-1][0]:
            salida.append("</li>")
        else:
            inicio = re.match(r"\d+", m.group(2))
            salida.append(f'<ol start="{inicio.group(0)}">' if inicio and inicio.group(0) != "1" else f"<{tipo}>")
            pila.append((nivel, tipo))
        cuerpo = re.sub(r"^\[( |x)\]\s+", lambda c: "☑ " if c.group(1) == "x" else "☐ ", m.group(3))
        salida.append(f"<li>{en_linea(cuerpo)}")
    while pila:
        salida.append(f"</li></{pila.pop()[1]}>")
    return "".join(salida)


def tabla_html(lineas: list[str]) -> str:
    celdas = [[c.strip() for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))] for ln in lineas]
    cuerpo = [f for f in celdas[2:] if any(f)]
    if not cuerpo:
        return ""
    fila = lambda f, e: "<tr>" + "".join(f"<{e}>{en_linea(c)}</{e}>" for c in f) + "</tr>"  # noqa: E731
    return f'<div class="tabla"><table><thead>{fila(celdas[0], "th")}</thead><tbody>{"".join(fila(f, "td") for f in cuerpo)}</tbody></table></div>'


def a_html(md: str, nivel: int = 0) -> str:
    """Convierte markdown; `nivel` baja los encabezados para que encajen bajo el título de la sección."""
    md = programa_mod.sin_comentarios(re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.DOTALL))
    lineas, salida, i = md.splitlines(), [], 0
    item = re.compile(r"^\s*([-*+]|\d+[.)])\s+")
    while i < len(lineas):
        ln = lineas[i]
        if not ln.strip():
            i += 1
        elif ln.lstrip().startswith("```"):
            j = next((k for k in range(i + 1, len(lineas)) if lineas[k].lstrip().startswith("```")), len(lineas))
            salida.append(f"<pre><code>{html.escape(chr(10).join(lineas[i + 1:j]))}</code></pre>")
            i = j + 1
        elif re.match(r"^#{1,6}\s", ln):
            n = len(ln) - len(ln.lstrip("#"))
            salida.append(f"<h{min(6, n + nivel)}>{en_linea(ln.lstrip('#').strip())}</h{min(6, n + nivel)}>")
            i += 1
        elif re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", ln):
            i += 1  # los separadores del archivo no aportan nada en la página
        elif ln.lstrip().startswith("|") and i + 1 < len(lineas) and re.match(r"^\s*\|?[\s:|-]+$", lineas[i + 1]):
            j = i
            while j < len(lineas) and lineas[j].lstrip().startswith("|"):
                j += 1
            salida.append(tabla_html(lineas[i:j]))
            i = j
        elif ln.lstrip().startswith(">"):
            j = i
            while j < len(lineas) and lineas[j].lstrip().startswith(">"):
                j += 1
            salida.append(f"<blockquote><p>{en_linea(' '.join(x.lstrip().lstrip('>').strip() for x in lineas[i:j]))}</p></blockquote>")
            i = j
        elif item.match(ln):
            j = i
            while j < len(lineas) and lineas[j].strip() and (item.match(lineas[j]) or lineas[j].startswith((" ", "\t"))):
                j += 1
            salida.append(lista_html(lineas[i:j]))
            i = j
        else:
            j = i + 1
            while j < len(lineas) and lineas[j].strip() and not re.match(r"^(\s*([-*+]|\d+[.)])\s+|#{1,6}\s|\||>|```)", lineas[j]):
                j += 1
            salida.append(f"<p>{en_linea(' '.join(x.strip() for x in lineas[i:j]))}</p>")
            i = j
    return "\n".join(salida)


# ---------- mapa de relaciones ----------

def trazar(mods: dict) -> tuple[list[list[str]], dict[tuple[str, str], list[str]]]:
    """Columnas del mapa y camino de cada relación.

    Una relación que salta columnas reserva un paso en cada una, para que su línea no cruce por
    detrás de módulos ajenos. Después se ordena cada columna acercando cada elemento a sus vecinos.
    """
    columnas = [list(o) for o in programa_mod.olas(mods)]
    nivel = {i: n for n, c in enumerate(columnas) for i in c}
    caminos, antes, despues = {}, {}, {}
    for i, m in mods.items():
        for d in (d for d in dict.fromkeys(m["depende"]) if d in nivel and i in nivel):
            pasos = [f"{d}>{i}@{n}" for n in range(nivel[d] + 1, nivel[i])]
            for n, paso in enumerate(pasos, nivel[d] + 1):
                columnas[n].append(paso)
            caminos[(d, i)] = [d, *pasos, i]
            for u, v in zip(caminos[(d, i)], caminos[(d, i)][1:]):
                antes.setdefault(v, []).append(u)
                despues.setdefault(u, []).append(v)

    def alturas() -> dict[str, float]:
        return {i: (n + 0.5) / len(c) for c in columnas for n, i in enumerate(c)}

    def cruces() -> int:
        alto, nivel_de = alturas(), {i: n for n, c in enumerate(columnas) for i in c}
        tramos = [(nivel_de[u], alto[u], alto[v]) for c in caminos.values() for u, v in zip(c, c[1:])]
        return sum(1 for n, x in enumerate(tramos) for y in tramos[n + 1:] if x[0] == y[0] and (x[1] - y[1]) * (x[2] - y[2]) < 0)

    mejor, menos = [list(c) for c in columnas], cruces()
    for vuelta in range(12):
        vecinos = antes if vuelta % 2 == 0 else despues
        for c in columnas if vuelta % 2 == 0 else columnas[::-1]:
            alto = alturas()
            c.sort(key=lambda i: (sum(alto[v] for v in vecinos[i]) / len(vecinos[i]) if vecinos.get(i) else alto[i], i))
        if cruces() < menos:
            mejor, menos = [list(c) for c in columnas], cruces()
    return mejor, caminos


def mapa_svg(mods: dict, ediciones: list[str]) -> str:
    columnas, caminos = trazar(mods)
    if not columnas:
        return "<p>El mapa no se puede dibujar: hay una dependencia circular. Ejecuta <code>programa.py validar</code>.</p>"
    grosor = lambda i: ALTO if i in mods else 6  # noqa: E731
    altura = lambda c: sum(grosor(i) for i in c) + (len(c) - 1) * HUECO_Y  # noqa: E731
    alto = MARGEN * 2 + max(altura(c) for c in columnas)
    ancho = MARGEN * 2 + len(columnas) * ANCHO + (len(columnas) - 1) * HUECO_X
    pos = {}
    for x, c in enumerate(columnas):
        y = (alto - altura(c)) / 2
        for i in c:
            pos[i] = (MARGEN + x * (ANCHO + HUECO_X), y)
            y += grosor(i) + HUECO_Y
    s = [f'<svg viewBox="0 0 {ancho} {alto:.0f}" width="{ancho}" height="{alto:.0f}" style="min-width:{ancho * 0.72:.0f}px" role="group" aria-label="Mapa de relaciones entre módulos">',
         '<defs><marker id="punta" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z"/></marker></defs>']
    for (d, i), camino in caminos.items():
        trazo = ""
        for u, v in zip(camino, camino[1:]):
            x1, y1, x2, y2 = pos[u][0] + ANCHO, pos[u][1] + grosor(u) / 2, pos[v][0], pos[v][1] + grosor(v) / 2
            trazo += f"{'L' if trazo else 'M'}{x1} {y1:.1f}C{x1 + 46} {y1:.1f} {x2 - 46} {y2:.1f} {x2 - (2 if v == i else 0)} {y2:.1f}"
        usa = ", ".join(c["que"] for c in mods[i]["consume"] if c["modulo"] == d)
        s.append(f'<path class="arista{" opcional" if d in mods[i]["opcional"] else ""}" data-de="{d}" data-a="{i}" marker-end="url(#punta)" d="{trazo}">'
                 f"<title>{html.escape(mods[i]['nombre'])} usa {html.escape(mods[d]['nombre'])}{': ' + html.escape(usa) if usa else ''}</title></path>")
    for i, m in mods.items():
        x, y = pos[i]
        nombre = m["nombre"] if len(m["nombre"]) <= 23 else m["nombre"][:22].rstrip() + "…"
        eds = "|".join(programa_mod.ediciones_de(m, ediciones))
        s.append(f'<g class="nodo" data-id="{i}" data-ediciones="{html.escape(eds)}" tabindex="0" role="button" aria-label="{html.escape(m["nombre"])}, {m["prioridad"]}, {m["estado"]}">'
                 f"<title>{html.escape(m['nombre'])}</title>"
                 f'<rect x="{x}" y="{y:.1f}" width="{ANCHO}" height="{ALTO}" rx="5"/>'
                 f'<text x="{x + 12}" y="{y + 19:.1f}">{html.escape(nombre)}</text>'
                 f'<text class="sub" x="{x + 12}" y="{y + 35:.1f}">{html.escape(m["prioridad"])} · {ICONO[m["estado"]]} {m["estado"]}</text></g>')
    return "".join(s) + "</svg>"


# ---------- página ----------

def leer(*rutas: Path) -> str:
    f = next((r for r in rutas if r.is_file()), None)
    return f.read_text(encoding="utf-8") if f else ""


def sin_titulo(md: str) -> str:
    return re.sub(r"\A\s*(---\n.*?\n---\n\s*)?# [^\n]*\n", "", md, count=1, flags=re.DOTALL)


def desplegable(titulo: str, cuerpo: str, abierto: bool = False) -> str:
    return f"<details{' open' if abierto else ''}><summary>{html.escape(titulo)}</summary>{cuerpo}</details>" if cuerpo.strip() else ""


def avance(carpeta: Path) -> str:
    f = tareas_mod.buscar_tasks(carpeta)
    texto = f.read_text(encoding="utf-8") if f else ""
    ts = tareas_mod.tareas(texto)
    total = len(ts) + len(tareas_mod.sin_leer(texto))  # las mal escritas cuentan, y como no hechas
    return f"{sum(t['hecha'] for t in ts)} de {cuenta(total, 'tarea hecha', 'tareas hechas')}" if total else ""


def cuenta(n: int, uno: str, varios: str) -> str:
    return f"{n} {uno if n == 1 else varios}"


def palabra_edicion(glosario: str) -> tuple[str, str]:
    """(singular, plural) de «edición» en este proyecto: el término del glosario que la tiene en su _Evitar_."""
    palabra = "Edición"
    for nombre, cuerpo in re.findall(r"^\*\*(.+?)\*\*:?[ \t]*\n((?:(?!\*\*|#).*\n?)*)", programa_mod.sin_comentarios(glosario), flags=re.MULTILINE):
        evitar = re.search(r"^_Evitar_:?\s*(.+)$", cuerpo, flags=re.MULTILINE)
        evitados = [tareas_mod.normal(re.sub(r"\(.*?\)", "", x)) for x in (evitar.group(1).split(",") if evitar else [])]
        if tareas_mod.normal(nombre) in ("edicion", "ediciones"):
            break  # el glosario ya la llama así
        if tareas_mod.normal(nombre) != "plan" and {"edicion", "ediciones"} & set(evitados):
            palabra = nombre.rstrip(":").strip()
            break
    if palabra.endswith("ón"):
        return palabra, palabra[:-2] + "ones"
    if palabra.endswith("z"):
        return palabra, palabra[:-1] + "ces"
    return palabra, palabra + ("s" if palabra[-1] in "aeiouáéó" else "es")


def explicar_reglas(cuerpo: str, programa: str) -> str:
    """Un «T-6» suelto no dice nada a quien no escribió el spec: pasa a ser el nombre de la regla, con enlace a ella."""
    limpio = programa_mod.sin_comentarios(programa)
    temas = dict(re.findall(r"^-\s+\*\*(T-\d+)\s*·\s*(.+?):?\*\*", limpio, flags=re.MULTILINE))
    criterios = dict(re.findall(r"^-\s+\*\*(CP-\d+)\b:?\*\*:?\s*(.+)$", limpio, flags=re.MULTILINE))
    temas |= criterios
    if not temas:
        return cuerpo
    destinos: set[str] = set()

    def ancla(m: re.Match) -> str:
        if m.group(1) not in temas or m.group(1) in destinos:
            return m.group(0)
        destinos.add(m.group(1))
        return f'<li id="{m.group(1).lower()}"><strong>{m.group(1)}'
    for seccion in ("inicio", "politicas"):
        inicio = cuerpo.find(f'<section id="{seccion}">')
        fin = cuerpo.find("</section>", inicio)
        if inicio >= 0:
            cuerpo = cuerpo[:inicio] + re.sub(r"<li><strong>((?:T|CP)-\d+)\b", ancla, cuerpo[inicio:fin]) + cuerpo[fin:]

    def enlace(m: re.Match) -> str:
        codigo = m.group(0)
        if codigo not in destinos:
            return codigo
        texto = codigo if codigo in criterios else f"{html.escape(temas[codigo])} · {codigo}"
        return f'<a href="#{codigo.lower()}" title="{html.escape(temas[codigo])}">{texto}</a>'
    partes, dentro, definicion = re.split(r"(<[^>]+>)", cuerpo), 0, False
    for n, x in enumerate(partes):
        if x.startswith("<"):
            etiqueta = re.match(r"</?(\w+)", x)
            if etiqueta and etiqueta.group(1) in ("a", "code", "svg", "summary"):
                dentro += -1 if x.startswith("</") else 1
            definicion = x.startswith(('<li id="t-', '<li id="cp-')) or (definicion and x == "<strong>")
        elif x and not dentro and not definicion:
            partes[n] = re.sub(r"\b(?:T|CP)-\d+\b", enlace, x)
    return "".join(partes)


def enlaces(ids: list[str], mods: dict) -> str:
    return ", ".join(f'<a href="#m-{i}">{html.escape(mods[i]["nombre"])}</a>' if i in mods else html.escape(i) for i in ids) or "—"


def ficha(m: dict, mods: dict, ediciones: list[str], palabra: tuple[str, str]) -> str:
    necesita = []
    for d in m["depende"]:
        usos = [c for c in m["consume"] if c["modulo"] == d]
        detalle = "; ".join(c["que"] + (f" ({c['para']})" if c["para"] else "") for c in usos)
        necesita.append(f"<li>{enlaces([d], mods)}{' (solo donde esté incluido)' if d in m['opcional'] else ''}{': ' + en_linea(detalle) if detalle else ''}</li>")
    usan = []
    for u in programa_mod.usado_por(mods, m["id"]):
        que = ", ".join(c["que"] for c in mods[u]["consume"] if c["modulo"] == m["id"])
        usan.append(f"<li>{enlaces([u], mods)}{': ' + en_linea(que) if que else ''}</li>")
    datos = [f"{ICONO[m['estado']]} {m['estado']}", f"Prioridad {m['prioridad']}"]
    if ediciones:
        datos.append(f"En cualquier {palabra[0].lower()}" if set(programa_mod.ediciones_de(m, ediciones)) == set(ediciones) else f"{palabra[1]}: " + ", ".join(m["ediciones"]))
    datos += [avance(m["carpeta"])] if avance(m["carpeta"]) else []
    spec = leer(m["carpeta"] / "SPEC.draft.md")
    partes = [f'<article id="m-{m["id"]}" class="ficha buscable"><h3>{html.escape(m["nombre"])}</h3>',
              f'<p class="datos">{" · ".join(html.escape(d) for d in datos)}</p>',
              a_html(m["resumen"]) if m["resumen"] and not m["resumen"].startswith("<") else '<p class="nota">Este módulo todavía no tiene resumen.</p>',
              '<div class="dos">',
              f"<div><h4>Necesita de</h4>{'<ul>' + ''.join(necesita) + '</ul>' if necesita else '<p>Ningún otro módulo.</p>'}</div>",
              f"<div><h4>Lo usan</h4>{'<ul>' + ''.join(usan) + '</ul>' if usan else '<p>Ningún otro módulo.</p>'}</div></div>"]
    if m["expone"]:
        partes.append("<h4>Qué ofrece a los demás</h4><ul>" + "".join(
            f"<li><strong>{en_linea(e['que'])}</strong>{': ' + en_linea(e['detalle'].lstrip(': ')) if e['detalle'] else ''}</li>" for e in m["expone"]) + "</ul>")
    if m["entidades"]:
        partes.append(f"<h4>Datos que administra</h4><p>{en_linea(', '.join(m['entidades']))}</p>")
    partes.append(desplegable("Especificación completa", a_html(sin_titulo(spec), 2)))
    return "".join(partes) + "</article>"


def glosario_html(md: str) -> str:
    terminos = re.findall(r"^\*\*(.+?)\*\*:?[ \t]*\n?((?:(?!\*\*|#|---|\s*$).+\n?)*)", programa_mod.sin_comentarios(md), flags=re.MULTILINE)
    s = []
    for nombre, cuerpo in sorted(terminos, key=lambda t: tareas_mod.normal(t[0])):
        if nombre.startswith("["):
            continue
        texto = " · ".join(en_linea(x.strip()) for x in cuerpo.splitlines() if x.strip())
        s.append(f'<div class="buscable"><dt>{en_linea(nombre.rstrip(":"))}</dt><dd>{texto}</dd></div>')
    return f"<dl>{''.join(s)}</dl>" if s else ""


def adrs_html(*carpetas: Path) -> str:
    carpeta = next((c for c in carpetas if c.is_dir()), None)
    s = []
    for f in sorted(carpeta.glob("*.md")) if carpeta else []:
        md = f.read_text(encoding="utf-8")
        titulo = re.search(r"^# (.+)$", md, flags=re.MULTILINE)
        s.append(f'<div class="buscable">{desplegable(titulo.group(1) if titulo else f.stem, a_html(sin_titulo(md), 2))}</div>')
    return "".join(s)


def tabla_ediciones(mods: dict, ediciones: list[str]) -> str:
    cab = "".join(f"<th>{html.escape(e)}</th>" for e in ediciones)
    filas = "".join(
        f'<tr><td>{enlaces([i], mods)}</td>' + "".join(
            f'<td class="centro">{"<span aria-label=incluido>●</span>" if e in programa_mod.ediciones_de(m, ediciones) else "<span aria-label=no>–</span>"}</td>' for e in ediciones) + "</tr>"
        for i, m in mods.items())
    return f'<div class="tabla"><table><thead><tr><th>Módulo</th>{cab}</tr></thead><tbody>{filas}</tbody></table></div>'


def construir(ruta: Path, hoy: str) -> str:
    memoria = ruta / ".specfounder"
    p = programa_mod.cargar(ruta)
    contexto = leer(memoria / "CONTEXT.draft.md", ruta / "CONTEXT.md")
    secciones: list[tuple[str, str, str]] = []  # (id, título, html)
    subnav, seleccion = "", ""
    if p:
        mods, eds = p["modulos"], p["ediciones"]
        orden = [i for ola in programa_mod.olas(mods) for i in ola] or sorted(mods)
        mods = {i: mods[i] for i in orden}
        titulo = p["nombre"]
        una, varias = palabra = palabra_edicion(contexto)
        cabecera = lambda h: h.replace("<th>Edición</th>", f"<th>{html.escape(una)}</th>")  # noqa: E731
        ap = lambda t: cabecera(a_html(programa_mod.apartado(p["texto"], t)))  # noqa: E731
        vision = programa_mod.apartado(p["texto"], "Visión")
        listos = sum(m["estado"] not in ("pendiente", "en curso") for m in mods.values())
        intro = ("" if vision.startswith("<") else a_html(vision)) + f'<p class="datos">{cuenta(len(mods), "módulo", "módulos")} · {cuenta(listos, "especificado", "especificados")}</p>'
        secciones.append(("inicio", "El producto", intro + "".join(
            f"<h3>{t}</h3>{ap(t)}" for t in ("Criterios de éxito", "Fuera de alcance", "Supuestos sin validar") if ap(t))))
        if eds:
            seleccion = '<label>' + html.escape(una) + ' <select id="edicion"><option value="">Cualquiera</option>' + "".join(
                f"<option>{html.escape(e)}</option>" for e in eds) + "</select></label>"
        if mods:
            secciones.append(("mapa", "Mapa de relaciones",
                f'<div class="barra"><p>La flecha va del módulo que ofrece algo al que lo usa; discontinua, si lo usa solo donde esté incluido. Elige un módulo para ver solo sus relaciones.</p>{seleccion}</div>'
                f'<div class="lienzo">{mapa_svg(mods, eds)}</div><p id="detalle" aria-live="polite"></p>'))
            secciones.append(("modulos", "Módulos", "".join(ficha(m, mods, eds, palabra) for m in mods.values())))
            subnav = "<ul>" + "".join(f'<li><a href="#m-{i}">{html.escape(m["nombre"])}</a></li>' for i, m in mods.items()) + "</ul>"
        if eds:
            detalle = "".join(f"<h3>{html.escape(tit)}</h3>{ap(t)}" for t, tit in (("Ediciones", varias), ("Planes", "Planes")) if ap(t))
            secciones.append(("ediciones", f"{varias} y planes", detalle + (f"<h3>Qué incluye cada {html.escape(una.lower())}</h3>" + tabla_ediciones(mods, eds) if mods else "")))
        for ident, t, tit in (("perfiles", "Perfiles de usuario", "Perfiles de usuario"), ("politicas", "Políticas transversales", "Reglas que cumplen todos los módulos"),
                                ("arquitectura", "Arquitectura", "Arquitectura")):
            if ap(t):
                secciones.append((ident, tit, ap(t)))
    else:
        f = tareas_mod.buscar_spec(ruta)
        if not f:
            return ""
        spec = f.read_text(encoding="utf-8")
        t = re.search(r"^# (?:SPEC\s*[—–-]\s*)?(.+)$", spec, flags=re.MULTILINE)
        titulo = t.group(1).strip() if t else ruta.name
        for n, (nombre, cuerpo) in enumerate(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", spec, flags=re.MULTILINE | re.DOTALL), 1):
            extra = f'<p class="datos">{avance(ruta)}</p>' if n == 1 and avance(ruta) else ""
            secciones.append((f"s{n}", re.sub(r"^\d+\.\s*", "", nombre), extra + a_html(cuerpo)))
    for ident, t, cuerpo in (("glosario", "Glosario", glosario_html(contexto)),
                             ("decisiones", "Decisiones de arquitectura", adrs_html(memoria / "adr", ruta / "docs" / "adr"))):
        if cuerpo:
            secciones.append((ident, t, cuerpo))
    nav = "".join(f'<li><a href="#{i}">{html.escape(t)}</a>{subnav if i == "modulos" else ""}</li>' for i, t, _ in secciones)
    cuerpo = "".join(f'<section id="{i}"><h2>{html.escape(t)}</h2>{c}</section>' for i, t, c in secciones)
    if p:
        cuerpo = explicar_reglas(cuerpo, p["texto"])
    return (PAGINA.replace("@@ESTILO@@", ESTILO).replace("@@GUION@@", GUION).replace("@@TITULO@@", html.escape(titulo))
            .replace("@@FECHA@@", hoy).replace("@@NAV@@", nav).replace("@@CUERPO@@", cuerpo))


ESTILO = """
:root{color-scheme:light dark;--fondo:#f7f8f6;--papel:#fff;--tinta:#1c2521;--suave:#5b6761;--linea:#d5dbd7;--acento:#0a6650;--tenue:#e4efea}
@media(prefers-color-scheme:dark){:root{--fondo:#141917;--papel:#1c2320;--tinta:#e6ebe8;--suave:#9eaaa4;--linea:#36413c;--acento:#6cc9ab;--tenue:#20382f}}
*{box-sizing:border-box}html{scroll-padding-top:1rem}
body{margin:0;background:var(--fondo);color:var(--tinta);font:16px/1.6 system-ui,sans-serif;display:grid;grid-template-columns:250px minmax(0,1fr)}
nav{position:sticky;top:0;height:100vh;overflow:auto;padding:1.5rem 1rem 2rem 1.5rem;border-right:1px solid var(--linea);font-size:.92rem}
nav ul{list-style:none;margin:0;padding:0}nav ul ul{padding-left:.8rem;margin:.1rem 0 .5rem}nav a{display:block;padding:.2rem 0;color:var(--tinta);text-decoration:none}nav ul ul a{color:var(--suave)}nav a:hover{color:var(--acento);text-decoration:underline}
nav input{width:100%;margin:0 0 1rem;padding:.45rem .6rem;font:inherit;color:inherit;background:var(--papel);border:1px solid var(--linea);border-radius:5px}
main{padding:2rem clamp(1rem,4vw,3.5rem) 5rem;min-width:0}
h1{font-size:2rem;line-height:1.2;margin:0 0 .3rem;text-wrap:balance}h2{font-size:1.45rem;margin:3.2rem 0 1rem;padding-bottom:.4rem;border-bottom:1px solid var(--linea)}
h3{font-size:1.12rem;margin:1.6rem 0 .5rem}h4,h5,h6{font-size:.98rem;margin:1.2rem 0 .3rem}
p,li,dd,blockquote{max-width:72ch}p{margin:.5rem 0}ul,ol{margin:.4rem 0;padding-left:1.4rem}a{color:var(--acento)}
.datos,.nota{color:var(--suave);font-size:.92rem}.ficha{padding:1.3rem 0 1.5rem;border-bottom:1px solid var(--linea)}.ficha h3{margin-top:0;font-size:1.25rem}
.dos{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:0 2rem}
details{margin:1rem 0;background:var(--papel);border:1px solid var(--linea);border-radius:6px;padding:0 1rem}details[open]{padding-bottom:1rem}summary{cursor:pointer;padding:.6rem 0;font-weight:600}
.tabla,.lienzo{overflow-x:auto}table{border-collapse:collapse;font-size:.93rem;margin:.6rem 0}th,td{text-align:left;vertical-align:top;padding:.45rem .9rem .45rem 0;border-bottom:1px solid var(--linea)}th{color:var(--suave);font-weight:600}td.centro{color:var(--acento)}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.88em;background:var(--tenue);padding:.1em .3em;border-radius:3px}pre{overflow-x:auto;background:var(--tenue);padding:.8rem;border-radius:5px}pre code{padding:0;background:none}
blockquote{margin:.6rem 0;padding-left:1rem;border-left:1px solid var(--linea);color:var(--suave)}dt{font-weight:600;margin-top:.9rem}dd{margin:0}
.barra{display:flex;flex-wrap:wrap;gap:.5rem 2rem;align-items:center;justify-content:space-between}select{font:inherit;color:inherit;background:var(--papel);border:1px solid var(--linea);border-radius:5px;padding:.3rem}
.lienzo{background:var(--papel);border:1px solid var(--linea);border-radius:6px}.lienzo svg{display:block;max-width:100%;height:auto;font-family:inherit}
.nodo{cursor:pointer}.nodo rect{fill:var(--papel);stroke:var(--suave)}.nodo text{fill:var(--tinta);font-size:13.5px;font-weight:600}.nodo .sub{fill:var(--suave);font-size:11.5px;font-weight:400}
.nodo:hover rect,.nodo:focus-visible rect{stroke:var(--acento);stroke-width:2}.nodo:focus{outline:none}.nodo.activo rect{fill:var(--tenue);stroke:var(--acento);stroke-width:2}
.arista{fill:none;stroke:var(--suave);stroke-opacity:.5;stroke-width:1.3}#punta path{fill:var(--suave)}.arista.activo{stroke:var(--acento);stroke-opacity:1;stroke-width:2}
.arista.opcional{stroke-dasharray:5 4}
.tenue{opacity:.16}[hidden]{display:none!important}
@media(max-width:820px){body{display:block}nav{position:static;height:auto;border-right:0;border-bottom:1px solid var(--linea);padding:1rem}nav ul ul{display:none}}
@media print{body{display:block}nav,.barra label{display:none}h2,.ficha h3{break-after:avoid}}
"""

GUION = """
const $$=(s,r=document)=>[...r.querySelectorAll(s)];
const nodos=$$('.nodo'),aristas=$$('.arista'),detalle=document.getElementById('detalle'),edicion=document.getElementById('edicion');
let activo=null;
const nombre=id=>nodos.find(n=>n.dataset.id===id).querySelector('title').textContent;
function pintar(){
  const e=edicion?edicion.value:'',fuera=new Set(nodos.filter(n=>e&&!n.dataset.ediciones.split('|').includes(e)).map(n=>n.dataset.id));
  const de=aristas.filter(a=>a.dataset.a===activo).map(a=>a.dataset.de),a=aristas.filter(x=>x.dataset.de===activo).map(x=>x.dataset.a);
  const cerca=new Set([activo,...de,...a]);
  nodos.forEach(n=>{const i=n.dataset.id;n.classList.toggle('activo',i===activo);n.classList.toggle('tenue',fuera.has(i)||(activo!==null&&!cerca.has(i)))});
  aristas.forEach(x=>{const mia=x.dataset.de===activo||x.dataset.a===activo,f=fuera.has(x.dataset.de)||fuera.has(x.dataset.a);x.classList.toggle('activo',mia&&!f);x.classList.toggle('tenue',f||(activo!==null&&!mia))});
  if(!detalle)return;detalle.textContent='';if(activo===null)return;
  const l=v=>v.length?v.map(nombre).join(', '):'ninguno',enlace=document.createElement('a');enlace.href='#m-'+activo;enlace.textContent=nombre(activo);
  detalle.append(enlace,'. Necesita de: '+l(de)+'. Lo usan: '+l(a)+'.');
}
nodos.forEach(n=>{const f=()=>{activo=activo===n.dataset.id?null:n.dataset.id;pintar()};n.addEventListener('click',f);n.addEventListener('keydown',k=>{if(k.key==='Enter'||k.key===' '){k.preventDefault();f()}})});
if(edicion)edicion.addEventListener('change',pintar);
const plano=t=>t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');
const buscables=($$('.buscable').length?$$('.buscable, main > section:not(:has(.buscable))'):$$('main > section')).map(b=>[b,plano(b.textContent)]);
const vacio=document.getElementById('vacio');
document.getElementById('buscar').addEventListener('input',ev=>{
  const q=plano(ev.target.value.trim());
  buscables.forEach(([b,t])=>{b.hidden=q!==''&&!t.includes(q)});
  $$('main > section').forEach(s=>{if($$('.buscable',s).length)s.hidden=q!==''&&!$$('.buscable:not([hidden])',s).length});
  vacio.hidden=$$('main > section:not([hidden])').length>0;
});
let cerrados=[];
addEventListener('beforeprint',()=>{cerrados=$$('details:not([open])');cerrados.forEach(d=>d.open=true)});
addEventListener('afterprint',()=>cerrados.forEach(d=>d.open=false));
"""

PAGINA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITULO@@: especificación</title>
<style>@@ESTILO@@</style>
</head>
<body>
<nav aria-label="Contenido"><input id="buscar" type="search" placeholder="Buscar en la página" aria-label="Buscar en la página"><ul>@@NAV@@</ul></nav>
<main>
<h1>@@TITULO@@</h1>
<p class="datos">Especificación generada el @@FECHA@@ a partir de los archivos del proyecto.</p>
<p id="vacio" hidden>Nada coincide con la búsqueda.</p>
@@CUERPO@@
</main>
<script>@@GUION@@</script>
</body>
</html>
"""


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    from html.parser import HTMLParser

    class Equilibrio(HTMLParser):
        """Falla si una etiqueta se cierra fuera de orden o queda abierta."""
        VACIAS = {"meta", "input", "br", "path", "rect"}

        def __init__(self) -> None:
            super().__init__()
            self.pila: list[str] = []
            self.ids: list[str] = []
            self.destinos: list[str] = []

        def handle_starttag(self, tag, attrs):
            d = dict(attrs)
            self.ids += [d["id"]] if "id" in d else []
            self.destinos += [d["href"][1:]] if d.get("href", "").startswith("#") else []
            if tag not in self.VACIAS or (tag == "path" and "class" in d):
                self.pila.append(tag)

        def handle_startendtag(self, tag, attrs):
            pass

        def handle_endtag(self, tag):
            assert self.pila and self.pila[-1] == tag, (tag, self.pila[-5:])
            self.pila.pop()

    def revisar(pagina: str) -> None:
        e = Equilibrio()
        e.feed(pagina)
        assert not e.pila, e.pila
        assert len(e.ids) == len(set(e.ids)), "ids repetidos"
        assert not set(e.destinos) - set(e.ids), set(e.destinos) - set(e.ids)
        assert "http" not in re.sub(r"<main>.*</main>", "", pagina, flags=re.DOTALL), "la página no carga nada externo"

    md = "# T\n\nUno **dos** `a<b` <script>x</script>\nsigue\n\n- a\n  - b\n  - c\n- d\n\n1. x\n2. y\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n[z](javascript:alert)\n\n```\n<k>\n```\n"
    h = a_html(md, 1)
    for esperado in ("<h2>T</h2>", "<strong>dos</strong> <code>a&lt;b</code> &lt;script&gt;", "<li>a<ul><li>b</li><li>c</li></ul></li><li>d</li>",
                     "<ol><li>x</li><li>y</li></ol>", "<td>1</td>", "<p>z</p>", "&lt;k&gt;"):
        assert esperado in h, (esperado, h)
    assert "javascript" not in h and tabla_html(["| A |", "|---|", "| |"]) == ""

    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        ruta = Path(d)
        assert main(["spec_html.py", d]) == 1
        memoria = ruta / ".specfounder"
        (memoria / "adr").mkdir(parents=True)
        (memoria / "SPEC.draft.md").write_text("# SPEC — Demo\n\n## 1. Visión\nAlgo.\n\n## 2. Usuarios\n- **A:** b\n", encoding="utf-8")
        (memoria / "CONTEXT.draft.md").write_text("# Demo\n\n## Lenguaje\n\n**Factura**:\nDocumento de cobro.\n_Evitar_: recibo\n", encoding="utf-8")
        (memoria / "adr" / "0001-x.md").write_text("# Una sola base\n\nPorque sí.\n", encoding="utf-8")
        assert main(["spec_html.py", d]) == 0
        pagina = (ruta / "docs" / "especificacion.html").read_text(encoding="utf-8")
        revisar(pagina)
        for esperado in ("<h1>Demo</h1>", 'id="s2"', "<dt>Factura</dt>", "Documento de cobro. · <em>Evitar</em>: recibo", "Una sola base"):
            assert esperado in pagina, esperado
        assert "<svg" not in pagina
        (ruta / "TASKS.md").write_text("- [x] TG-1 · a · cubre S3.X · prueba: SC-1\n- [ ] TG-2: b\n", encoding="utf-8")
        assert avance(ruta) == "1 de 2 tareas hechas" and avance(ruta / "docs") == ""
        (ruta / "TASKS.md").unlink()

        for args in (["iniciar", "Demo & Cía"], ["nuevo", "base", "Base", "--resumen", "Lo común."],
                     ["nuevo", "uso", "Uso <raro>", "--depende", "base?", "--resumen", "Usa la base."]):
            assert programa_mod.main(["programa.py", *args, d]) == 0
        f = memoria / "modulos" / "uso" / "MODULO.md"
        f.write_text(f.read_text(encoding="utf-8").replace("## Entidades", "- base: **Leer dato** — para pintar\n\n## Entidades"), encoding="utf-8")
        (memoria / "modulos" / "uso" / "session.md").write_text('---\nphase: "emitido"\n---\n', encoding="utf-8")
        g = memoria / "PROGRAMA.md"
        g.write_text(g.read_text(encoding="utf-8").replace("|---|---|---|\n\n## Planes", "|---|---|---|\n| Tienda | comercios | caja |\n\n## Planes")
                     .replace("|---|---|---|---|\n", "|---|---|---|---|\n| Gratis | Todas | 1 | T-6 |\n| Pro | Todas | 9 | T-99 |\n")
                     .replace("- **T-1 ·", "- **T-6 · Límites & topes:** avisa; ver T-6.\n- **T-1 ·"), encoding="utf-8")
        (memoria / "CONTEXT.draft.md").write_text("**Plan**:\nLo que paga.\n_Evitar_: edición\n\n**Versión**:\nSegún el negocio.\n_Evitar_: edición (del producto), paquete\n", encoding="utf-8")
        assert main(["spec_html.py", d, "--salida", str(ruta / "x" / "y.html")]) == 0
        pagina = (ruta / "x" / "y.html").read_text(encoding="utf-8")
        revisar(pagina)
        for esperado in ("Demo &amp; Cía", 'class="arista opcional" data-de="base" data-a="uso"', "solo donde esté incluido", "1 especificado<", "Leer dato (para pintar)", "Uso &lt;raro&gt;", 'id="m-uso"'):
            assert esperado in pagina, esperado
        for esperado in ("Versiones y planes", "<th>Versión</th>", "En cualquier versión", 'id="t-6"><strong>T-6 · Límites',
                         '<td><a href="#t-6" title="Límites &amp; topes">Límites &amp; topes · T-6</a></td>', 'id="cp-1"', "<td>T-99</td>"):
            assert esperado in pagina, esperado
        assert palabra_edicion("") == ("Edición", "Ediciones") and palabra_edicion("**Edición**:\nx\n\n**Paquete**:\ny\n_Evitar_: edición\n")[1] == "Ediciones"
        assert "<raro>" not in pagina and "≤ 2 párrafos" not in pagina, "ni html sin escapar ni ayudas de plantilla"
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    salida = None
    if "--salida" in args:
        i = args.index("--salida")
        if i + 1 >= len(args):
            print(__doc__, file=sys.stderr)
            return 2
        salida = Path(args[i + 1]).expanduser()
        args = args[:i] + args[i + 2:]
    if len(args) > 1 or any(a.startswith("--") for a in args):
        print(__doc__, file=sys.stderr)
        return 2
    ruta = Path(args[0] if args else ".").expanduser().resolve()
    pagina = construir(ruta, date.today().isoformat())
    if not pagina:
        print(f"✗ no hay PROGRAMA.md ni SPEC en {ruta}", file=sys.stderr)
        return 1
    salida = salida or ruta / "docs" / "especificacion.html"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(pagina, encoding="utf-8")
    print(f"escrito {salida} ({len(pagina.encode('utf-8')) / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
