#!/usr/bin/env python3
"""sesion.py — guarda, comprueba y retoma una sesión de SpecFounder (session.md + journal.md).

Guardar a mano son dos escrituras, y la que se olvida es la segunda: el journal crece y session.md se
queda atrás. `guardar` hace las dos de una vez y pone la hora y las cuentas del glosario y los ADR.

Uso (RUTA = proyecto; por defecto, la carpeta actual):
  sesion.py guardar [RUTA] [--modulo ID]     lee por stdin qué ha pasado y qué toca ahora:

      sesion.py guardar <<'SESION'
      evento: S3.R2 ✅ · Q1 acepta a · Q2 «facturar sin conexión, no»
      current_question_id: S3.R3

      ## Siguiente acción
      <la ronda que vas a preguntar, literal: con sus opciones y tu recomendación>

      ## Ramas abiertas
      - [ ] <lo que queda por cerrar>
      SESION

      - Un `evento:` por cada cosa que ha pasado, con su prefijo: es la línea del journal.
      - Los campos de session.md que cambian, con su nombre (`phase: cierre`, `s3_elementos: completa`).
        Lo que no se nombra se conserva.
      - «Ramas abiertas», solo si cambian; «ninguna» las vacía. Con solo NOTA, CANON o ADR-NNNN la
        pregunta pendiente sigue siendo la misma: basta el evento.
      - Si algo no cuadra dice qué, y no escribe nada.
  sesion.py comprobar [RUTA] [--modulo ID]   ¿se puede retomar?, ¿se ha quedado atrás respecto al journal?
  sesion.py retomar [RUTA] [--modulo ID]     resumen para el usuario, siguiente acción literal y final del journal
  sesion.py --self-test

Exit 0 bien · 1 no guardado, sesión con fallos o inexistente · 2 uso incorrecto.
"""
from __future__ import annotations

import difflib
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # se ejecuta en cada respuesta: sin __pycache__ en el proyecto ni en el plugin
sys.path.insert(0, str(Path(__file__).resolve().parent))
import programa as programa_mod  # noqa: E402

SECCIONES = ("s1_vision", "s2_actores", "s3_elementos", "s4_estructura", "s5_forma", "s6_restricciones")
CAMPOS = ("spec_founder_version", "session_id", "created_at", "updated_at", "domain", "methodology", "project_mode",
          "project_name", "project_root", "scope", "phase", "vision_mode", "current_section", "current_question_id",
          "sections", "glossary_terms", "adr_count", "riesgo", "observabilidad")
VALORES = {
    "domain": ("software", "novela", "serie-imagenes", "guion-video", "custom"),
    "methodology": ("openspec", "github-spec-kit", "generic-sdd", "creative-bible"),
    "project_mode": ("nuevo", "nuevo-con-material", "existente", "re-spec-parcial", "glosario-urgente"),
    "scope": ("proyecto", "programa", "modulo"),
    "phase": ("seleccion", "exploracion", "vision", "entrevista", "cierre", "emitido"),
    "vision_mode": ("", "generada", "aportada", "derivada"),
    "riesgo": ("", "si", "no"),
    "observabilidad": ("", "si", "no"),
    **{s: ("pendiente", "en_curso", "completa") for s in SECCIONES},
}
CREATIVOS = ("novela", "serie-imagenes", "guion-video")
DEL_SCRIPT = ("updated_at", "project_root", "glossary_terms", "adr_count")  # los pone él: si llegan, se ignoran
NUMEROS = ("current_section", "glossary_terms", "adr_count")
DE_PARTIDA = {**{c: "" for c in CAMPOS if c != "sections"}, **{s: "pendiente" for s in SECCIONES},
              **{c: "0" for c in NUMEROS}, "scope": "proyecto", "phase": "seleccion", "project_root": "."}
ETIQUETAS = {  # las de domains/<dominio>.md
    "software": ("Visión del Producto", "Usuarios y Casos de Uso", "Funcionalidades por Módulo", "Flujos de Usuario",
                 "Arquitectura", "Requisitos No Funcionales"),
    "novela": ("Premisa y Tema", "Personajes y Facciones", "Tramas y Subtramas", "Estructura Narrativa",
               "Mundo y Escenarios", "Tono, Estilo y Formato"),
    "serie-imagenes": ("Concepto Visual", "Personajes / Sujetos Consistentes", "Rasgos Recurrentes", "Línea de la Serie",
                       "Guía de Estilo Visual", "Restricciones de Producción"),
    "guion-video": ("Logline", "Personajes y Voces", "Beats / Mensajes Clave", "Fraccionamiento por Partes",
                    "Formato y Producción", "Restricciones"),
}
SIN_PERFIL = ("Visión", "Actores", "Elementos", "Estructura", "Forma", "Restricciones")
APARTADOS = {"accion": "Siguiente acción", "ramas": "Ramas abiertas"}
SIN_RAMAS = "- [ ] (ninguna aún)"
PREFIJO = r"(?:SEL|SOL|MAP|CANON|EMIT|CORTE|NOTA|ADR-\d+|(?:S\d|CIERRE)\.\w+)"
ES_EVENTO = re.compile(rf"(?:[-*]\s+)?(?:\d{{4}}-\d\d-\d\d\S*\s*·\s*)?{PREFIJO}(?:\s*[✅❌])?(?:\s*·\s*|:\s+)\S")
NO_MUEVE = re.compile(r"(?:NOTA|CANON|ADR)\b")  # tras estos eventos, la pregunta pendiente es la misma
NO_DECIDE = re.compile(r"(?:NOTA|MAP|EMIT|CORTE)\b|SOL\b(?!\s*✅)")  # el resto decide algo, aunque el prefijo no sea del esquema (VIS.2)
PREGUNTA = re.compile(r"(?:S\d|CIERRE)\.")
COMENTARIO = r"^<!--(?:(?!-->).)*-->[ \t]*\n?"  # solo al empezar línea: dentro de un texto es contenido
MAX_LINEAS = 60  # de session.md, sin contar la ronda pendiente
ULTIMAS = 15  # entradas del journal que enseña `retomar`
REINTENTO = timedelta(minutes=15)  # el mismo guardado otra vez: no se repite en el journal


# ---------- lectura ----------

def leer(f: Path) -> str:
    return f.read_text(encoding="utf-8-sig").replace("\r\n", "\n") if f.is_file() else ""


def sin_comentarios(t: str) -> str:
    return re.sub(COMENTARIO, "", t, flags=re.DOTALL | re.MULTILINE)


def plano(t: str) -> str:
    """Sin acentos ni mayúsculas, para comparar."""
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def corto(t: str, n: int = 90) -> str:
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n - 1] + "…"


def valor(bruto: str) -> str:
    """`"x"  # ayuda` → x."""
    bruto = bruto.strip()
    m = re.match(r"""(?:"((?:[^"\\]|\\.)*)"|'([^']*)')\s*(?:#|$)""", bruto)
    if m:
        return re.sub(r"\\(.)", r"\1", m.group(1)) if m.group(1) is not None else m.group(2)
    v = re.sub(r"(?:^|\s+)#.*$", "", bruto).strip()
    return "" if v in ("null", "~") else v


def opcion(clave: str, v: str) -> str:
    """El valor válido que corresponde a `v` («En curso» → en_curso); si no hay ninguno, `v`."""
    def junto(t: str) -> str:
        return re.sub(r"[\s_-]", "", plano(t))
    return next((o for o in VALORES[clave] if junto(o) == junto(v)), v)


def canon(clave: str) -> str:
    """s3 y s3_lo_que_sea son la sección 3."""
    m = re.fullmatch(r"s([1-6])(?:_\w+)?", clave)
    return SECCIONES[int(m.group(1)) - 1] if m else clave


def cual(titulo: str) -> str:
    """Qué apartado del cursor abre un título: "accion", "ramas" o "" (otro)."""
    t = re.sub(r"^[\W\d_]+", "", plano(titulo))
    return next((k for k, nombre in APARTADOS.items() if t.startswith(plano(nombre))), "")


def bloques(lineas: list[str], cercas: bool = True) -> list[list]:
    """El cuerpo partido por sus títulos de nivel 1 y 2: [[título, líneas], …]. Dentro de ``` no hay títulos."""
    r, dentro = [["", []]], False
    for ln in lineas:
        if cercas and re.match(r"\s*(?:```|~~~)", ln):
            dentro = not dentro
        if not dentro and re.match(r"#{1,2}\s+\S", ln):
            r.append([ln, []])
        else:
            r[-1][1].append(ln)
    return bloques(lineas, False) if dentro else r  # una cerca sin cerrar no se traga el resto


def leer_sesion(texto: str) -> dict:
    """session.md → {"trozos": [[clave, líneas]], "valores": {clave: valor}, "cuerpo": bloques}."""
    m = re.match(r"\s*---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", texto, flags=re.DOTALL)
    trozos: list[list] = []
    for ln in m.group(1).split("\n") if m else []:
        clave = re.match(r"([A-Za-z_][\w-]*):", ln)
        if clave or not trozos:
            trozos.append([clave.group(1) if clave else "", [ln]])
        else:
            trozos[-1][1].append(ln)
    valores = {canon(k): valor(ls[0].split(":", 1)[1]) for k, ls in trozos if k and k != "sections"}
    for lineas in (ls for k, ls in trozos if k == "sections"):
        for n, estado in re.findall(r"\bs([1-6])(?:_\w+)?\s*:\s*[\"']?([^\"'#,}\n]*)", "\n".join(lineas)):
            valores[SECCIONES[int(n) - 1]] = valor(estado)
    valores.update({k: opcion(k, valores[k]) for k in VALORES if k in valores})
    return {"trozos": trozos, "valores": valores, "cuerpo": bloques((texto[m.end():] if m else texto).split("\n"))}


def sin_cita(t: str) -> str:
    """El texto de un apartado, sin el `> ` de la cita ni líneas vacías alrededor."""
    lineas = t.split("\n")
    if all(ln.lstrip().startswith(">") for ln in lineas if ln.strip()):
        lineas = [re.sub(r"^\s*> ?", "", ln) for ln in lineas]
    return re.sub(r"\A(?:[ \t]*\n)+", "", "\n".join(ln.rstrip() for ln in lineas)).rstrip()


def apartado(s: dict, k: str) -> str:
    return sin_cita(sin_comentarios("\n".join(next((ls for t, ls in s["cuerpo"] if cual(t) == k), []))))


def hueca(accion: str) -> bool:
    """Sin rellenar: vacía, o el texto de ayuda de la plantilla."""
    return not accion or accion.startswith("(Pregunta exacta que toca") or bool(re.fullmatch(r"<[^<>]*>", accion))


def invalidos(v: dict) -> list[str]:
    r = [f"{k}: «{corto(v[k])}» no vale; usa {', '.join(o or chr(34) * 2 for o in VALORES[k])}"
         for k in VALORES if v.get(k) and v[k] not in VALORES[k]]
    if not re.fullmatch(r"[0-6]?", v.get("current_section", "")):
        r.append(f"current_section: «{corto(v['current_section'])}» no vale; va de 0 (selección) a 6")
    if not re.fullmatch(r"[\w.-]*", v.get("current_question_id", "")):
        r.append(f"current_question_id: «{corto(v['current_question_id'])}» no vale; es un id sin espacios (S3.R3)")
    return r


def momento(t: str) -> tuple[str, int, int]:
    """La fecha con la que empieza `t`: en UTC, cuántos caracteres de ella son fiables (día, minuto o segundo) y dónde acaba."""
    m = re.match(r"(\d{4}-\d\d-\d\d)(?:[T ](\d\d:\d\d)(:\d\d)?(?:\.\d+)?\s?(Z|UTC|GMT|[+-]\d\d:?\d\d)?)?", t)
    if not m:
        return "", 0, 0
    dia, hora, seg, zona = m.groups()
    try:
        d = datetime.strptime(f"{dia} {hora or '00:00'}{seg or ':00'}", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return "", 0, 0
    if zona and zona[0] in "+-":
        desfase = timedelta(hours=int(zona[1:3]), minutes=int(zona[-2:]))
        d += desfase if zona[0] == "-" else -desfase
    return d.strftime("%Y-%m-%dT%H:%M:%S"), 19 if seg else 16 if hora else 10, m.end()


def entradas(journal: str) -> list[dict]:
    """Las entradas con fecha del journal: {"cuando", "fiable", "texto", "linea": posición}."""
    r = []
    for i, ln in enumerate(sin_comentarios(journal).split("\n")):
        t = re.sub(r"^\s*(?:[-*]\s+)?[*_`\[]*", "", ln)
        cuando, fiable, fin = momento(t)
        if cuando:
            r.append({"cuando": cuando, "fiable": fiable, "texto": t[fin:].lstrip(" ·|—–-:*_`]").rstrip(), "linea": i})
    return r


def id_de(evento: str) -> str:
    """`S3.R2 ✅ · …` → S3.R2"""
    return re.match(r"[\w.-]*", evento).group(0).upper()


def posteriores(s: dict, lista: list[dict]) -> list[dict]:
    """Entradas del journal más nuevas que el último guardado de session.md, a la precisión que tengan las dos fechas."""
    cuando, fiable, _ = momento(s["valores"].get("updated_at", ""))
    return [e for e in lista if cuando and e["cuando"][:min(fiable, e["fiable"])] > cuando[:min(fiable, e["fiable"])]]


def respondidas(eventos: list[str]) -> set[str]:
    """Ids que ya no se preguntan. Tras una selección o una emisión empieza otro ciclo y vuelven a valer."""
    ids: set[str] = set()
    for i in map(id_de, eventos):
        ids = set() if i in ("SEL", "EMIT") else ids | {i}
    return ids


# ---------- lo que llega por stdin ----------

def limpiar_evento(t: str) -> str:
    """Una sola línea, sin viñeta ni fecha (la pone el script) y con el prefijo separado por ` · `."""
    t = " ".join(t.split())
    if t.count('"') == 2 and t[0] == t[-1] == '"':
        t = t[1:-1].strip()
    t = re.sub(r"^[-*]\s+", "", t)
    fin = momento(t)[2]
    t = t[fin:].lstrip(" ·|—–-") if fin else t
    t = re.sub(r"^[*_`]+([^*_`·]+)[*_`]+", r"\1", t)
    if re.match(r"NOTA [^·]{1,30}·\s*\S", t):  # «NOTA drift · …» lo busca sf-drift tal cual
        return t
    return re.sub(rf"^({PREFIJO}(?:\s*[✅❌])?)\s*[:·—–-]*\s+(?=\S)", r"\1 · ", t)


def leer_pedido(texto: str, propias: set[str]) -> tuple[dict, list[str]]:
    """El texto de `guardar` → {"eventos", "campos", "accion", "ramas"} y los errores de forma."""
    p: dict = {"eventos": [], "campos": {}, "accion": None, "ramas": None}
    conocidas = {*CAMPOS, *SECCIONES, *propias}
    errores: list[str] = []
    donde, en_evento = "", False
    texto = re.sub(r"\n[ \t]*SESION\s*\Z", "\n", texto.replace("\r\n", "\n").replace("\r", "\n"))  # el cierre del heredoc, si va sangrado
    for ln in texto.split("\n"):
        titulo, limpia = re.match(r" {0,3}(#{1,6})\s+(.*)", ln), ln.strip()
        nombre = titulo.group(2) if titulo else ""
        if cual(nombre):
            donde = cual(nombre)
            p[donde] = p[donde] or []
        elif titulo and (len(titulo.group(1)) < 3 if donde == "ramas" else not donde and not plano(nombre).startswith("sesion")):
            errores.append(f"apartado «{corto(nombre)}»: session.md solo guarda la siguiente acción y las ramas abiertas; "
                           "lo demás va al journal, con `evento: NOTA · …`")
        elif donde:
            p[donde].append(ln)
        elif limpia and limpia != "---" and not titulo:
            m = re.match(r"(?:[-*]\s+)?(?:sections\.)?([A-Za-z_][\w-]*)\s*:(?!//)\s*(.*)$", limpia)
            clave = canon(m.group(1).lower()) if m else ""
            if clave == "evento" or ES_EVENTO.match(limpia):
                p["eventos"].append(m.group(2) if clave == "evento" else limpia)
                en_evento = True
            elif clave in conocidas:
                en_evento = False
                if clave != "sections":
                    p["campos"][clave] = m.group(2)
                elif valor(m.group(2)):
                    errores.append("sections: pon cada sección en su línea (`s3_elementos: completa`)")
            elif m and not ln[0].isspace() and re.fullmatch(r"[a-z][a-z0-9_]*", m.group(1)):
                cerca = difflib.get_close_matches(clave, sorted({"evento", *conocidas}), n=1)
                errores.append(f"no conozco el campo «{clave}»" + (f"; ¿es «{cerca[0]}»?" if cerca else "")
                               + (" Si es parte del evento, déjalo en su misma línea." if en_evento else ""))
            elif en_evento:
                p["eventos"][-1] += " " + limpia
            else:
                errores.append(f"no entiendo la línea «{corto(limpia)}»: va `evento: …`, `campo: valor` o un apartado `## …`")
    p["eventos"] = [e for e in map(limpiar_evento, p["eventos"]) if e]
    for e in p["eventos"]:
        if not re.match(r"[^·<]{1,40}·\s*\S", e):
            errores.append(f"evento «{corto(e)}»: falta el prefijo o el resumen. Va `evento: S3.R2 ✅ · lo decidido` "
                           "(prefijos: SEL, SOL, MAP, S3.R2, S3.Q1, S3.LOTE, CIERRE.R1, CANON, ADR-0001, EMIT, CORTE, NOTA)")
    return p, errores


def leer_ramas(lineas: list[str]) -> list[str]:
    utiles = [ln.rstrip() for ln in sin_comentarios("\n".join(lineas)).split("\n") if ln.strip()]
    if all(re.fullmatch(r"(?:[-*]\s*)?(?:\[.?\]\s*)?\(?ningun[ao](?: (?:aun|abierta|pendiente))?\)?\.?", plano(ln.strip())) for ln in utiles):
        return [SIN_RAMAS]
    return [ln if re.match(r"\s|[-*>]\s|\d+[.)]\s", ln) else f"- {ln}" if re.match(r"\[.\]\s", ln) else f"- [ ] {ln}" for ln in utiles]


# ---------- escritura ----------

def campo(clave: str, v: str) -> str:
    v = " ".join(v.split()).replace("\\", "/").replace('"', "'")
    return f"{clave}: {v}" if clave in NUMEROS and v.isdigit() else f'{clave}: "{v}"'


def componer(s: dict) -> str:
    """session.md entero: mismos campos en el mismo orden. Lo que no es del esquema se copia tal cual."""
    v, frontal, hechas = s["valores"], [], set()
    for clave, lineas in [*s["trozos"], *([c, []] for c in CAMPOS if v.get(c, "x"))]:  # de los que falten, solo los que dicen algo
        if clave in CAMPOS and clave in hechas or canon(clave) in SECCIONES:
            continue
        hechas.add(clave)
        if clave == "sections":
            frontal += ["sections:", *(f'  {k}: "{v[k]}"' for k in SECCIONES)]
            frontal += [ln for ln in lineas[1:] if ln.strip() and not re.match(r"\s*s[1-6]\w*\s*:", ln)]
        else:
            frontal += [campo(clave, v[clave])] if clave in CAMPOS else lineas
    cuerpo = [ln for titulo, lineas in s["cuerpo"] for ln in ([titulo] if titulo else []) + lineas]
    return "---\n" + "\n".join(frontal) + "\n---\n" + "\n".join(cuerpo).rstrip() + "\n"


def poner(s: dict, k: str, lineas: list[str]) -> None:
    """Cambia un apartado; conserva su título y los comentarios HTML del final. Si falta, lo crea en su sitio."""
    for b in s["cuerpo"]:
        if cual(b[0]) == k:
            cola = re.search(rf"(?:{COMENTARIO}\s*)+\Z", "\n".join(b[1]), flags=re.DOTALL | re.MULTILINE)
            b[1] = [*lineas, "", *([cola.group(0).strip(), ""] if cola else [])]
            return
    i = next((i for i, (t, _) in enumerate(s["cuerpo"]) if (cual(t) == "accion" if k == "ramas" else t.startswith("# "))), 0)
    if not s["cuerpo"][i][1] or s["cuerpo"][i][1][-1].strip():
        s["cuerpo"][i][1].append("")
    s["cuerpo"].insert(i + 1, [f"## {APARTADOS[k]}", [*lineas, ""]])


def escribir(f: Path, texto: str) -> None:
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_bytes(texto.encode("utf-8"))  # sin que Windows cambie los saltos de línea
    os.replace(tmp, f)


def plantilla(nombre: str, raiz: Path) -> str:
    try:
        return programa_mod.plantilla_cruda(nombre, raiz)
    except FileNotFoundError:
        return ""


def anotar(f: Path, journal: str, eventos: list[str], ahora: datetime, nombre: str, raiz: Path) -> bool:
    """Añade los eventos al final del journal, o lo crea. True si es un reintento: ya estaban y no se repiten."""
    ultimas = entradas(journal)[-len(eventos):] if eventos else []
    limite = (ahora - REINTENTO).strftime("%Y-%m-%dT%H:%M:%S")
    repetido = bool(eventos) and [e["texto"] for e in ultimas] == eventos and all(e["cuando"] >= limite for e in ultimas)
    if not journal.strip():
        cabecera = plantilla("journal.template.md", raiz) or "# Journal — <nombre del proyecto>\n"
        journal = cabecera.replace("<nombre del proyecto>", nombre).rstrip() + "\n\n"
        escribir(f, journal)
    if eventos and not repetido:
        with f.open("a", encoding="utf-8", newline="\n") as destino:
            destino.write(("" if journal.endswith("\n") else "\n") + "".join(f"- {ahora:%Y-%m-%dT%H:%M:%SZ} · {e}\n" for e in eventos))
    return repetido


def en_curso(memoria: Path) -> list[str]:
    """Módulos con la entrevista abierta, si es un programa."""
    if not (memoria / "PROGRAMA.md").is_file():
        return []
    return [d.name for d in sorted((memoria / "modulos").glob("*/")) if programa_mod.estado_modulo(d) == "en curso"]


def progreso(v: dict) -> list[str]:
    return [{"completa": "✅", "en_curso": "⏳"}.get(v.get(s, ""), "⬜") for s in SECCIONES]


def abrir_la_actual(v: dict) -> None:
    """La sección actual está en curso al llegar a ella y mientras la pregunta pendiente sea suya, aunque se haya dado por completa."""
    n = v["current_section"]
    if v["phase"] in ("vision", "entrevista") and re.fullmatch("[1-6]", n):
        if v[SECCIONES[int(n) - 1]] == "pendiente" or v["current_question_id"].upper().startswith(f"S{n}."):
            v[SECCIONES[int(n) - 1]] = "en_curso"


def aplicar(v: dict, campos: dict, ids: list[str]) -> list[str]:
    """Pasa a `v` los campos pedidos y lo que se deduce de ellos. Devuelve los errores."""
    antes = dict(v)
    for k, bruto in campos.items():
        x = " ".join(valor(bruto).split()).replace('"', "'")
        if k in DEL_SCRIPT or k not in DE_PARTIDA or not x and "" not in VALORES.get(k, ("",)):
            continue
        v[k] = opcion(k, x) if k in VALORES else re.sub(r"^[Ss](?=\d$)", "", x) or "0" if k == "current_section" else x
    errores = invalidos(v)
    if errores:
        return errores
    toca, pedida = v["current_question_id"].upper(), "current_question_id" in campos
    seccion = re.match(r"S([1-6])\.", toca) if pedida else None
    if seccion and "current_section" not in campos:
        v["current_section"] = seccion.group(1)
    if seccion and ("phase" not in campos and v["phase"] in ("seleccion", "exploracion") or v["phase"] == "vision" and toca[1] > "1"):
        v["phase"] = "vision" if toca[1] == "1" and v["project_mode"] in ("", "nuevo") else "entrevista"
    elif "phase" not in campos and pedida and toca.startswith("CIERRE.") and v["phase"] in ("vision", "entrevista"):
        v["phase"] = "cierre"
    if v["domain"] in CREATIVOS:
        v["methodology"] = v["methodology"] or "creative-bible"
    if v["scope"] == "programa" and v["phase"] == "emitido" != antes["phase"]:  # lo común se cierra entero: no va por secciones
        v.update({s: "completa" for s in SECCIONES if s not in campos})
    if v["phase"] in ("cierre", "emitido") and not pedida and (v["phase"] != antes["phase"] or toca in ids):
        v["current_question_id"] = ""
    abrir_la_actual(v)
    if v["phase"] in ("vision", "entrevista"):
        contestadas = [i for i in ids if PREGUNTA.match(i)]
        if contestadas and not pedida:
            errores.append(f"has guardado {contestadas[-1]}: falta current_question_id con el id de lo que toca ahora")
        elif v["phase"] == "entrevista" and not v["current_question_id"] and v["project_mode"] != "glosario-urgente":
            errores.append("falta current_question_id: el id de la ronda que toca ahora (S3.R3)")
    faltan = [k for k in ("domain", "methodology", "project_mode") if not v[k]] if v["phase"] != "seleccion" == antes["phase"] else []
    return errores + ([f"para salir de la selección falta {', '.join(faltan)}"] if faltan else [])


def guardar(carpeta: Path, memoria: Path, entrada: str, ahora: datetime | None = None) -> tuple[list[str], list[str]]:
    """Añade los eventos al journal y reescribe session.md. Devuelve (errores, líneas para el hilo); con errores no escribe."""
    ahora = ahora or datetime.now(timezone.utc)
    f_sesion, f_journal = carpeta / "session.md", carpeta / "journal.md"
    previo, journal = leer(f_sesion), leer(f_journal)
    nueva = not previo.strip()
    s = leer_sesion(plantilla("session.template.md", memoria.parent) if nueva else previo)
    if nueva:
        s["valores"].update(session_id="", created_at="", updated_at="")
    elif not s["trozos"]:
        return ["session.md no empieza por su cabecera entre líneas `---`: repónla antes de guardar"], []
    p, errores = leer_pedido(entrada, {k.lower() for k, _ in s["trozos"] if k})
    campos, eventos, ids = p["campos"], p["eventos"], [id_de(e) for e in p["eventos"]]
    hay_cursor = bool(campos) or p["accion"] is not None or p["ramas"] is not None
    if not (errores or eventos or hay_cursor):
        return ["no ha llegado nada: va por stdin, con `guardar <<'SESION'` … `SESION`"], []
    if nueva and eventos and not (errores or hay_cursor) and all(map(NO_MUEVE.match, eventos)):
        carpeta.mkdir(parents=True, exist_ok=True)  # una nota no abre una entrevista: solo va al journal
        repetido = anotar(f_journal, journal, eventos, ahora, memoria.parent.name, memoria.parent)
        return [], [f"Anotado en {f_journal}{' (ya estaba)' if repetido else ''}: aquí no hay sesión"]
    cerrada = s["valores"].get("phase") in ("cierre", "emitido")
    antes = {**DE_PARTIDA, **{k: "completa" for k in SECCIONES if cerrada}, **{k: x for k, x in s["valores"].items() if x}}
    v = s["valores"] = dict(antes)
    errores += aplicar(v, campos, ids)

    # La siguiente acción: obligatoria si la pregunta pendiente ha cambiado
    accion = sin_cita("\n".join(p["accion"])) if p["accion"] is not None else apartado(s, "accion")
    reemite = antes["phase"] == "emitido"  # volver a emitir no cambia lo que toca
    avanza = nueva or not all(NO_MUEVE.match(e) or reemite and e.startswith("EMIT") for e in eventos) or any(v[k] != antes[k] for k in ("phase", "current_section", "current_question_id"))
    if p["accion"] is None and avanza:
        errores.append("falta el apartado `## Siguiente acción` con la ronda que toca ahora, literal")
    elif hueca(accion):
        errores.append("`## Siguiente acción` está sin rellenar: escribe la ronda que toca ahora, literal")
    toca, previa = v["current_question_id"].upper(), antes["current_question_id"].upper()
    cerradas = respondidas([e["texto"] for e in entradas(journal)] + eventos)
    if toca in cerradas and v["phase"] != "emitido" and (toca != previa or toca in ids):
        anunciada = any(id_de(e) == toca and not re.search("[✅❌]", e) for e in eventos)
        errores.append(f"{toca} va como evento y como lo que toca: si aún no la han respondido, quita ese evento (preguntar no se anota); si ya, pon en current_question_id la siguiente"
                       if anunciada else f"{toca} ya está respondida: pon en current_question_id lo que toca ahora (si le quedan preguntas, el id siguiente)")
    abiertos = en_curso(memoria) if carpeta == memoria else []
    if abiertos and v["phase"] == "emitido" and any(map(PREGUNTA.match, ids)):
        errores.append(f"lo común del programa ya está cerrado: si es de un módulo, añade `--modulo ID` (en curso: {', '.join(abiertos)})")
    if errores:
        return errores, []

    sello, avisos = ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), []
    nombre, nombre_antes = (x["project_name"] or memoria.parent.name for x in (v, antes))
    if v["project_root"] != ".":
        avisos.append("project_root llevaba una ruta de este equipo: ahora es «.»")
    if not antes["phase"] == v["phase"] == "emitido":  # después de emitir mandan los artefactos, no los borradores
        v.update({k: str(n) for k, n in programa_mod.cuentas(memoria).items()})
    v.update(project_root=".", updated_at=sello)
    if nueva:
        v.update(created_at=sello, session_id=f"{sello[:10]}-{re.sub(r'[^a-z0-9]+', '-', plano(nombre)).strip('-')}")
    for t in s["trozos"]:
        x = campos.get(t[0].lower()) if t[0] not in CAMPOS else None
        if x is not None and (valor(x) or len(t[1]) == 1):
            t[1] = [campo(t[0], valor(x))]
    if not any(t.startswith("# ") for t, _ in s["cuerpo"]):
        s["cuerpo"].insert(1, [f"# Sesión: {nombre}", [""]])
    for b in s["cuerpo"]:
        if b[0] in ("# Sesión: <nombre del proyecto>", f"# Sesión: {nombre_antes}"):
            b[0] = f"# Sesión: {nombre}"
    poner(s, "accion", [f"> {ln}".rstrip() for ln in accion.split("\n")])
    if p["ramas"] is not None or not any(cual(t) == "ramas" for t, _ in s["cuerpo"]):
        poner(s, "ramas", leer_ramas(p["ramas"] or []))
    texto = componer(s)

    # Primero el journal: si algo se corta aquí, el cursor queda atrás y se nota; al revés no se notaría
    carpeta.mkdir(parents=True, exist_ok=True)
    repetido = anotar(f_journal, journal, eventos, ahora, nombre, memoria.parent)
    escribir(f_sesion, texto)

    if previa and previa != toca and previa not in cerradas and not {"SEL", "EMIT", previa.split(".")[0]} & {i.split(".")[0] for i in ids}:
        avisos.append(f"{previa} no consta como respondida en el journal; si lo está, guarda `evento: {previa} · …`")
    hechas = 6 if v["phase"] in ("cierre", "emitido") and not cerrada else int(v["current_section"]) - 1 if v["current_section"] > antes["current_section"] else 0
    avisos += [f"{k} se queda en «{v[k]}»; si ya está cerrada, guarda `{k}: completa`" for k in SECCIONES[:hechas] if v[k] != "completa"]
    if p["accion"] is not None and toca and v["phase"] != "emitido" and "?" not in accion:
        avisos.append("la siguiente acción no lleva ninguna pregunta. Si es un resumen de la ronda, repite la orden con la ronda entera "
                      "(preguntas, opciones y recomendación): al retomar se enseña tal cual")
    if largo(s) > MAX_LINEAS:
        avisos.append(f"session.md lleva {largo(s)} líneas sin contar la ronda: el histórico va en journal.md")
    hecho = "ya estaba en el journal" if repetido else f"{len(eventos)} evento{'' if len(eventos) == 1 else 's'}" if eventos else "solo session.md"
    return [], [f"Guardado{f' en {carpeta}' if nueva else ''} · {hecho} · {v['phase']} {''.join(progreso(v))}"
                f"{' · toca ' + v['current_question_id'] if toca and v['phase'] != 'emitido' else ''} · glosario {v['glossary_terms']} · ADR {v['adr_count']}",
                *(f"· aviso: {a}" for a in avisos)]


# ---------- comprobar y retomar ----------

def largo(s: dict) -> int:
    """Líneas de session.md sin la ronda pendiente, que va literal y mide lo que mida."""
    return len(componer({**s, "valores": {**DE_PARTIDA, **s["valores"]}}).split("\n")) - len(apartado(s, "accion").split("\n"))


def comprobar(carpeta: Path, memoria: Path) -> tuple[list[str], list[str]]:
    """(fallos, avisos): si la sesión, tal como está en disco, dice qué se decidió y qué toca preguntar."""
    s, lista = leer_sesion(leer(carpeta / "session.md")), entradas(leer(carpeta / "journal.md"))
    v, fase = s["valores"], s["valores"].get("phase", "")
    exigidos = ["phase", "updated_at"]
    if fase != "emitido":  # con el spec emitido ya no hay entrevista que retomar
        exigidos += ["current_section", *SECCIONES] + (["domain", "methodology", "project_mode"] if fase != "seleccion" else [])
        exigidos += ["current_question_id"] if fase == "entrevista" and v.get("project_mode") != "glosario-urgente" else []
    faltan = [k for k in exigidos if not v.get(k)]
    fallos, avisos = ([f"session.md no dice {', '.join(faltan)}"] if faltan else []) + invalidos(v), []
    if hueca(apartado(s, "accion")):
        fallos.append("la siguiente acción está sin rellenar: al volver no se sabría qué preguntar")
    detras = posteriores(s, lista)
    emisiones = [i for i, e in enumerate(detras, 1) if fase == "emitido" and e["texto"].startswith("EMIT")]
    avanza = [e for e in detras[emisiones[-1] if emisiones else 0:]  # lo que se volvió a emitir ya no está pendiente
              if re.match(r"(?:SEL|SOL|MAP)\b", e["texto"]) or PREGUNTA.match(e["texto"]) or fase != "emitido" and not NO_MUEVE.match(e["texto"])]
    if detras:
        (fallos if avanza else avisos).append(f"session.md se ha quedado atrás: el journal tiene {len(detras)} entrada(s) posterior(es), "
                                              f"desde «{corto((avanza or detras)[0]['texto'], 60)}»")
    toca = v.get("current_question_id", "").upper()
    if fase != "emitido" and toca and toca in respondidas([e["texto"] for e in lista]):
        fallos.append(f"session.md pide {toca}, que ya está respondida en el journal")
    if not lista:
        avisos.append("journal.md no existe o no tiene entradas con fecha")
    if v.get("project_root", ".") not in ("", "."):
        avisos.append("project_root lleva una ruta de este equipo; `guardar` la cambia por «.»")
    distintas = [f"{k} dice {v.get(k) or 0} y hay {n}" for k, n in programa_mod.cuentas(memoria).items() if fase != "emitido" and (v.get(k) or "0") != str(n)]
    if distintas:
        avisos.append(f"{' · '.join(distintas)}; `guardar` lo pone al día")
    if largo(s) > MAX_LINEAS:
        avisos.append(f"session.md lleva {largo(s)} líneas sin contar la ronda: el histórico va en journal.md")
    return fallos, avisos


def ultima_decision(lista: list[dict]) -> str:
    textos = [e["texto"] for e in lista]
    return next((x for x in reversed(textos) if not NO_DECIDE.match(x)), textos[-1] if textos else "")


def retomar(carpeta: Path, memoria: Path) -> str:
    """Lo que hace falta para seguir: el resumen que ve el usuario y, aparte, lo que solo necesita el hilo."""
    s, journal = leer_sesion(leer(carpeta / "session.md")), leer(carpeta / "journal.md")
    v, lista = {**DE_PARTIDA, **s["valores"]}, entradas(journal)
    abrir_la_actual(v)
    ramas = [ln for ln in apartado(s, "ramas").split("\n") if ln.strip() and not re.match(r"\s*[-*]\s*\[[xX]\]", ln)]
    ramas = [] if leer_ramas(ramas) == [SIN_RAMAS] else ramas
    emitido = v["phase"] == "emitido"
    cuentas = {**v, **({} if emitido else programa_mod.cuentas(memoria))}
    salida = [f"🔄 Sesión recuperada — \"{v['project_name'] or memoria.parent.name}\" "
              f"({' · '.join(v[k] for k in ('domain', 'methodology', 'project_mode') if v[k]) or 'sin elegir'})"]
    salida += [f"Fase: {v['phase']}"] if v["phase"] != "entrevista" else []
    if any(s["valores"].get(k) for k in SECCIONES):
        nombres = ETIQUETAS.get(v["domain"], SIN_PERFIL)
        salida += ["Progreso:", *(f"  {icono} Sección {i} · {n}" for i, (icono, n) in enumerate(zip(progreso(v), nombres), 1))]
    salida += [f"Glosario: {cuentas['glossary_terms'] or 0} términos · ADRs: {cuentas['adr_count'] or 0}",
               f"Última decisión: {corto(ultima_decision(lista), 300) or 'ninguna en el journal'}",
               f"Ramas abiertas:{'' if ramas else ' ninguna'}", *ramas, "",
               f"▶️ Retomo aquí{' (' + v['current_question_id'] + ')' if v['current_question_id'] and not emitido else ''}:",
               apartado(s, "accion") or "(session.md no lo dice)", "", "--- Para ti, no para el usuario ---"]
    fallos, avisos = comprobar(carpeta, memoria)
    if fallos:
        salida += [*(f"⚠ {f}" for f in fallos), "Antes de preguntar, corrígelo con lo que dice el journal y guárdalo con `sesion.py guardar`."]
    salida += [f"· aviso: {a}" for a in avisos]
    otros = [corto(t.strip("# "), 60) for t, ls in s["cuerpo"] if t and not cual(t) and not t.startswith("# ") and any(ln.strip() for ln in ls)]
    if otros:
        salida.append(f"session.md tiene además: {' · '.join(otros)}")
    hay = [f for f in (memoria / "CONTEXT.draft.md", carpeta / "MODULO.md", carpeta / "SPEC.draft.md", memoria / "SYSTEM-MAP.md") if f.is_file()]
    if hay:
        salida.append("En disco (abre solo lo que pida el paso): " + " · ".join(f"{f.relative_to(memoria.parent).as_posix()} {max(1, round(f.stat().st_size / 1024))} KB" for f in hay))
    if lista:
        salida += [f"Journal, últimas {len(lista[-ULTIMAS:])} de {len(lista)} entradas:",
                   *sin_comentarios(journal).rstrip().split("\n")[lista[-ULTIMAS:][0]["linea"]:]]
    return "\n".join(salida)


# ---------- orden ----------

def raiz_proyecto(ruta: Path) -> Path:
    """La carpeta con .specfounder/, desde `ruta` hacia arriba y sin salir del repositorio; si no la hay, `ruta`."""
    for p in (ruta, *ruta.parents):
        if p == Path.home():
            break
        if (p / ".specfounder").is_dir():
            return p
        if (p / ".git").exists():
            break
    return ruta


def main(argv: list[str]) -> int:
    for flujo in (sys.stdout, sys.stderr):
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")  # en Windows, los símbolos no caben en la codificación por defecto
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args or args[0] not in ("guardar", "comprobar", "retomar"):
        print(__doc__)
        return 0 if args and args[0] in ("--help", "-h") else 2
    cmd, resto, modulo = args[0], args[1:], ""
    if "--modulo" in resto:
        i = resto.index("--modulo")
        modulo = resto[i + 1] if i + 1 < len(resto) else ""
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", modulo):
            print("✗ --modulo necesita el id del módulo (minúsculas, números y guiones)", file=sys.stderr)
            return 2
        resto = resto[:i] + resto[i + 2:]
    if len(resto) > 1 or any(x.startswith("-") for x in resto) or cmd == "guardar" and sys.stdin.isatty():
        print(f"✗ argumentos incorrectos para «{cmd}»\n{__doc__}", file=sys.stderr)
        return 2
    memoria = raiz_proyecto(Path(resto[0] if resto else ".").expanduser().resolve()) / ".specfounder"
    try:
        entrada = sys.stdin.buffer.read().decode("utf-8-sig") if cmd == "guardar" else ""
        return ejecutar(cmd, memoria, modulo, entrada)
    except UnicodeDecodeError:
        print("✗ hay texto que no está en UTF-8 (lo que llega por stdin, session.md, journal.md o CONTEXT.draft.md): no se ha guardado", file=sys.stderr)
    except OSError as e:
        print(f"✗ no se pudo leer o escribir ({e}). Repite la orden: lo que ya esté en el journal no se duplica", file=sys.stderr)
    return 1


def ejecutar(cmd: str, memoria: Path, modulo: str, entrada: str) -> int:
    carpeta = memoria / "modulos" / modulo if modulo else memoria
    if modulo and not (carpeta / "session.md").is_file():
        print(f"✗ el módulo «{modulo}» no tiene sesión: ábrela con `programa.py abrir {modulo}`", file=sys.stderr)
        return 1
    if cmd == "guardar":
        errores, lineas = guardar(carpeta, memoria, entrada)
        if errores:
            print("\n".join([*(f"✗ {e}" for e in errores), "No se ha guardado nada: corrígelo y repite la orden."]), file=sys.stderr)
            return 1
        print("\n".join(lineas))
        return 0

    abiertos = en_curso(memoria) if not modulo else []
    comun_cerrado = leer_sesion(leer(memoria / "session.md"))["valores"].get("phase", "emitido") == "emitido"
    if cmd == "retomar" and not modulo and comun_cerrado and (memoria / "PROGRAMA.md").is_file():
        if len(abiertos) != 1:
            print(f"Es un programa y lo común está cerrado. Módulos en curso: {', '.join(abiertos) or 'ninguno'}.\n"
                  + ("Elige uno y ejecuta `sesion.py retomar --modulo ID`." if abiertos else "`programa.py siguiente` dice cuál toca."))
            return 0
        carpeta = memoria / "modulos" / abiertos[0]
        print(f"Es un programa con un solo módulo en curso: {abiertos[0]}. `programa.py cargar {abiertos[0]}` lista lo que hay que leer.\n")
    if not (carpeta / "session.md").is_file():
        print(f"✗ no hay sesión en {carpeta}", file=sys.stderr)
        return 1
    if cmd == "retomar":
        print(retomar(carpeta, memoria))
        return 0
    fallos, avisos = [], []
    for c in (carpeta, *(memoria / "modulos" / m for m in abiertos)):
        donde = f"{c.name}: " if c != carpeta else ""
        f, a = comprobar(c, memoria)
        fallos, avisos = fallos + [donde + x for x in f], avisos + [donde + x for x in a]
    print("\n".join([*(f"✗ {x}" for x in fallos), *(f"· aviso: {x}" for x in avisos),
                     f"{'FAIL' if fallos else 'PASS'}: sesión ({len(fallos)} fallos, {len(avisos)} avisos)"]))
    return 1 if fallos else 0


# ---------- pruebas ----------

def self_test() -> int:
    import contextlib
    import io
    import tempfile
    from unittest import mock

    def correr(*args: str, entrada: str | bytes = "") -> tuple[int, str]:
        s, previo = io.StringIO(), sys.stdin
        sys.stdin = io.TextIOWrapper(io.BytesIO(entrada if isinstance(entrada, bytes) else entrada.encode("utf-8")))
        try:
            with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
                codigo = main(["sesion.py", *args])
        finally:
            sys.stdin = previo
        return codigo, s.getvalue()

    def valores(f: Path) -> dict:
        return leer_sesion(leer(f))["valores"]

    minuto = lambda m: datetime(2026, 7, 9, 10, m, tzinfo=timezone.utc)  # noqa: E731
    literal = ('1. ¿Precio «en $»? Vale $HOME, `rm -rf`, "comillas" y C:\\ruta; sí && no\n   a) sí\n\n## Detalle\n```\n# no es un título\n```\n'
               "<!-- wp:x --> al empezar línea\n> una cita")

    # El esquema, las plantillas y los perfiles de dominio dicen lo mismo que este script
    molde = leer_sesion(plantilla("session.template.md", Path(".")))
    assert [k for k, _ in molde["trozos"]] == list(CAMPOS), "la plantilla de session.md y CAMPOS no coinciden"
    ayuda = {k: ls[0].partition("#")[2] for k, ls in molde["trozos"]}
    assert all(o in ayuda[k] for k in VALORES if k in ayuda for o in VALORES[k] if o), "la plantilla no ofrece los mismos valores"
    for f in (Path(__file__).resolve().parent.parent / "specfounder-v2" / "domains").glob("*.md"):
        filas = re.findall(r"^\| [1-6] [^|]*\| \*\*(.+?)\*\*", f.read_text(encoding="utf-8"), flags=re.MULTILINE)
        assert f.stem not in ETIQUETAS or tuple(filas) == ETIQUETAS[f.stem], f"etiquetas de {f.name}: {filas}"
    esquema = leer(Path(__file__).resolve().parent.parent / "specfounder-v2" / "persistence" / "STATE-SCHEMA.md")
    if esquema:  # su ejemplo es una sesión que se puede retomar, y se presenta tal como dice
        with tempfile.TemporaryDirectory() as d:
            memoria = Path(d) / ".specfounder"
            (memoria / "adr").mkdir(parents=True)
            for nombre, texto in zip(("session.md", "journal.md"), re.findall(r"```markdown\n(.*?)\n```\n", esquema, flags=re.DOTALL)):
                (memoria / nombre).write_text(texto, encoding="utf-8")
            (memoria / "CONTEXT.draft.md").write_text("".join(f"**T{i}**: x\n" for i in range(7)), encoding="utf-8")
            (memoria / "adr" / "0001-x.md").write_text("# x\n", encoding="utf-8")
            assert comprobar(memoria, memoria) == ([], []), comprobar(memoria, memoria)
            visible = retomar(memoria, memoria).split("\n\n--- Para ti")[0]
            assert f"```\n{visible}\n```" in esquema, f"STATE-SCHEMA.md enseña otro resumen de retomada:\n{visible}"

    # Piezas
    for t, esperado in (
            ("- 2026-07-09T10:05Z · S3.R2 ✅ · a · b", "S3.R2 ✅ · a · b"), ("S3.R2: acepta", "S3.R2 · acepta"), ("**S3.R2** ✅ acepta", "S3.R2 ✅ · acepta"),
            ("NOTA drift · sin cambios", "NOTA drift · sin cambios"), ("NOTA el usuario\n vuelve", "NOTA · el usuario vuelve"), ("ADR-0002 — cola", "ADR-0002 · cola"),
            ('"CORTE · fin"', "CORTE · fin"), ("SAAS.R1 ✅ · planes", "SAAS.R1 ✅ · planes"), ("S3.Qa1 · 10:30-12:00", "S3.Qa1 · 10:30-12:00")):
        assert limpiar_evento(t) == esperado, (t, limpiar_evento(t))
    for t, esperado in (('"x"  # ayuda', "x"), ("null", ""), ("'uno'", "uno"), ("2  # n", "2"), (r'"a \"b\""', 'a "b"'), ('"Caja" grande', '"Caja" grande')):
        assert valor(t) == esperado, (t, valor(t))
    for guardado, entrada, atras in (
            ("2026-07-09T10:05:00Z", "2026-07-09T10:05:00Z", False), ("2026-07-09T10:05:00Z", "2026-07-09T10:05:01Z", True), ("2026-07-09T10:05:30Z", "2026-07-09T10:05Z", False),
            ("2026-07-09T10:05:30Z", "2026-07-09 10:06", True), ("2026-07-09T22:00:00Z", "2026-07-09", False), ("2026-07-09", "2026-07-10T01:00Z", True), ("2026-07-09", "2026-07-09T10:00:00Z", False),
            ("2026-07-09T14:00:00Z", "2026-07-09T10:30:00-04:00", True), ("2026-07-09T15:00:00Z", "2026-07-09T10:30:00-04:00", False), ("", "2026-07-09", False)):
        s = {"valores": {"updated_at": guardado}}
        assert bool(posteriores(s, entradas(f"- {entrada} · S1.R1 ✅ · x"))) == atras, (guardado, entrada)
    assert respondidas(["S1.R1 ✅ · x", "EMIT · y", "S1.R2 · z"]) == {"S1.R2"}, "tras emitir empieza otro ciclo"
    for textos, esperado in (
            (["SEL · a", "VIS.3 ✅ · visión", "NOTA ✅ · c"], 1), (["S1.R1 ✅ · a", "SOL · pedido", "MAP · x", "EMIT ✅ · y", "CORTE · z"], 0),
            (["SEL · a", "SOL ✅ · aprobada"], 1), (["CANON · a", "DECISIÓN · b", "NOTA · c"], 1), (["NOTA · a", "NOTA · b"], 1)):
        assert ultima_decision([{"texto": x} for x in textos]) == textos[esperado], textos
    for fase, n, toca, antes, queda in (
            ("vision", "1", "VIS.1", "pendiente", "en_curso"), ("entrevista", "2", "S2.R1", "completa", "en_curso"),
            ("entrevista", "3", "S2.Qa1", "completa", "completa"), ("cierre", "3", "S3.Q1", "completa", "completa")):
        v = {**DE_PARTIDA, "phase": fase, "current_section": n, "current_question_id": toca, SECCIONES[int(n) - 1]: antes}
        abrir_la_actual(v)
        assert v[SECCIONES[int(n) - 1]] == queda, (fase, n, toca)
    for pide, toca, queda in (({}, "S1.LOTE", "entrevista"), ({"phase": "exploracion"}, "S1.LOTE", "exploracion"), ({"phase": "vision"}, "S2.R1", "entrevista")):
        v = {**DE_PARTIDA, "domain": "software", "methodology": "generic-sdd", "project_mode": "existente", "phase": "exploracion"}
        assert not aplicar(v, {**pide, "current_question_id": toca}, []) and v["phase"] == queda, (pide, toca, v["phase"])

    assert correr()[0] == 2 and correr("nada")[0] == 2 and correr("--help")[0] == 0
    assert correr("guardar", "--modulo")[0] == 2 and correr("retomar", "--modulo", "../x")[0] == 2 and correr("guardar", "a", "b")[0] == 2 and correr("comprobar", "--json")[0] == 2

    with tempfile.TemporaryDirectory() as d:
        raiz = Path(d).resolve() / "Tienda Ágil"
        memoria, dentro = raiz / ".specfounder", raiz / "src" / "app"
        dentro.mkdir(parents=True)
        sesion, journal = memoria / "session.md", memoria / "journal.md"
        assert correr("comprobar", str(raiz))[0] == 1 and correr("retomar", str(raiz))[0] == 1 and not memoria.exists()

        # La primera respuesta crea la sesión; las de selección no llevan id
        cod, salida = correr("guardar", str(raiz), entrada="evento: SEL · domain=software\ndomain: software\n\n## Siguiente acción\n¿Metodología?")
        texto = leer(sesion)
        assert cod == 0 and str(memoria) in salida and "1 evento · seleccion ⬜⬜⬜⬜⬜⬜" in salida, salida
        assert "# Sesión: Tienda Ágil\n" in texto and "-tienda-agil\"" in texto and " # " not in texto and "\n> ¿Metodología?\n" in texto, texto
        assert valores(sesion)["project_name"] == "" and "SOLO-APPEND" in leer(journal) and "<nombre del proyecto>" not in texto + leer(journal)
        assert correr("comprobar", str(raiz)) == (0, "PASS: sesión (0 fallos, 0 avisos)\n"), correr("comprobar", str(raiz))
        cod, salida = correr("guardar", str(raiz), entrada="evento: SEL · mode=nuevo\nproject_mode: nuevo\ncurrent_question_id: S1.Q1\n## Siguiente acción\nx")
        assert cod == 1 and "falta methodology" in salida, salida

        # Desde una subcarpeta se guarda en la misma sesión, y se deducen la fase y la sección
        assert raiz_proyecto(dentro) == raiz
        cod, salida = correr("guardar", str(dentro), entrada=(
            'evento: SEL · methodology=openspec\nevento: SEL · mode=nuevo\nmethodology: OpenSpec\nproject_mode: Nuevo\nproject_name: Caja "Ágil"\n'
            "current_question_id: S1.Q1\n## Siguiente acción\n¿Visión?"))
        v = valores(sesion)
        assert cod == 0 and "2 eventos" in salida and (v["phase"], v["current_section"], v["s1_vision"], v["methodology"]) == ("vision", "1", "en_curso", "openspec"), (salida, v)
        assert "# Sesión: Caja 'Ágil'\n" in leer(sesion) and v["project_name"] == "Caja 'Ágil'"

        def paso(texto: str, m: int) -> tuple[list[str], list[str]]:
            return guardar(memoria, memoria, texto, minuto(m))

        journal.write_text(re.sub(r"^- \S+", "- 2026-07-09T10:00:00Z", leer(journal), flags=re.MULTILINE), encoding="utf-8")  # a partir de aquí, el reloj es fijo

        errores, lineas = paso(f"evento: S1.Q1 ✅ · acepta la visión A\nphase: vision\ns1: completa\ncurrent_question_id: S2.R1\n\n### Siguiente accion (ronda)\n{literal}\n\n## Ramas abiertas\nS2: ¿Operador es Supervisor?\n[ ] S3: tope\n[x] S1: ya resuelta\n", 1)
        v = valores(sesion)
        assert not errores and len(lineas) == 1 and "entrevista ✅⏳⬜⬜⬜⬜ · toca S2.R1" in lineas[0], (errores, lineas)
        assert v["updated_at"] == "2026-07-09T10:01:00Z" and "- [ ] S2: ¿Operador es Supervisor?\n- [ ] S3: tope\n" in leer(sesion)
        assert apartado(leer_sesion(leer(sesion)), "accion") == literal and literal in retomar(memoria, memoria), leer(sesion)
        assert leer(journal).endswith("- 2026-07-09T10:01:00Z · S1.Q1 ✅ · acepta la visión A\n")
        assert "- [ ] S3: tope" in retomar(memoria, memoria) and "ya resuelta" in leer(sesion) and "ya resuelta" not in retomar(memoria, memoria)

        # NOTA, CANON y ADR no cambian la pregunta pendiente; las cuentas salen del disco
        (memoria / "adr").mkdir()
        (memoria / "adr" / "0001-cola.md").write_text("# ADR-0001\n", encoding="utf-8")
        (memoria / "CONTEXT.draft.md").write_text("<!--\n**Ejemplo**: no cuenta\n-->\n**Caja**: x\n**Turno**: y\n", encoding="utf-8")
        assert "glossary_terms dice 0 y hay 2 · adr_count dice 0 y hay 1" in correr("comprobar", str(raiz))[1]
        errores, lineas = paso("evento: CANON · Turno ≠ jornada\nevento: ADR-0001 · cola\n  porque reintenta\nglossary_terms: 40", 2)
        assert not errores and lineas == ["Guardado · 2 eventos · entrevista ✅⏳⬜⬜⬜⬜ · toca S2.R1 · glosario 2 · ADR 1"], (errores, lineas)
        assert apartado(leer_sesion(leer(sesion)), "accion") == literal and "ADR-0001 · cola porque reintenta\n" in leer(journal) and "S3: tope" in leer(sesion)

        # Lo que no cuadra se rechaza sin escribir nada
        accion = "\n## Siguiente acción\nLa que toca"
        antes = {f: f.read_bytes() for f in memoria.rglob("*") if f.is_file()}
        for entrada, pista in (
                ("", "no ha llegado nada"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: S2.R2", "falta el apartado `## Siguiente acción`"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: S2.R2\n## Siguiente acción\n\n", "sin rellenar"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: S2.R2\n## Siguiente acción\n<la ronda que toca, literal>", "sin rellenar"),
                ("evento: S2.R1 ✅ · x" + accion, "has guardado S2.R1: falta current_question_id"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: S2.R1" + accion, "S2.R1 ya está respondida"),
                ("evento: S2.R1 · abro la ronda\ncurrent_question_id: S2.R1" + accion, "quita ese evento (preguntar no se anota)"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: S1.Q1" + accion, "S1.Q1 ya está respondida"),
                ("evento: S2.R1 ✅ · x\ncurrent_question_id: la dos" + accion, "«la dos» no vale"),
                ('evento: NOTA · x\ncurrent_question_id: ""' + accion, "falta current_question_id"),
                ("evento: acepta todo", "falta el prefijo"), ("evento: S2.R1", "falta el prefijo"),
                ("evento: NOTA · x\nfase: cierre" + accion, "¿es «phase»?"), ("evento: NOTA · x\nphase: cerrada" + accion, "phase: «cerrada» no vale; usa seleccion"),
                ("evento: NOTA · x\ncurrent_section: 9" + accion, "va de 0"), ("evento: NOTA · x\nmotivo: porque sí", "Si es parte del evento"),
                ("evento: NOTA · x\nsections: {s1: completa}", "cada sección en su línea"), ("evento: NOTA · x\nsections.s9: completa", "no conozco el campo «s9»"),
                ("acepta todo", "no entiendo la línea"),
                ("evento: NOTA · x\n## Notas\nalgo", "apartado «Notas»"), ("evento: NOTA · x\n## Ramas abiertas\n- [ ] a\n## Decisiones\n- b", "apartado «Decisiones»"),
                (b"evento: NOTA \xb7 x", "UTF-8")):
            cod, salida = correr("guardar", str(raiz), entrada=entrada)
            assert cod == 1 and pista in salida and "✗" in salida, (entrada, salida)
            assert {f: f.read_bytes() for f in memoria.rglob("*") if f.is_file()} == antes, f"ha escrito algo con {entrada!r}"

        # El mismo guardado otra vez no se repite en el journal; más tarde sí es otro
        ronda = "evento: S2.R1 ✅ · acepta todo\ncurrent_question_id: S2.R2\n## Siguiente acción\nRonda S2.R2\n## Ramas abiertas\nninguna"
        assert not paso(ronda, 5)[0] and "ya estaba en el journal" in paso(ronda + "\n      SESION\n", 15)[1][0] and leer(journal).count("S2.R1 ✅") == 1
        assert SIN_RAMAS in leer(sesion) and "S3: tope" not in leer(sesion) and "Ramas abiertas: ninguna" in retomar(memoria, memoria)
        assert not paso("evento: NOTA · vuelve mañana", 16)[0] and not paso("evento: NOTA · vuelve mañana", 40)[0] and leer(journal).count("vuelve mañana") == 2

        # Avisos que no impiden guardar: la pregunta anterior no consta, quedan secciones sin cerrar y la ronda está resumida
        errores, lineas = paso("evento: CORTE · sigue otro día\ncurrent_question_id: S3.R1\n## Siguiente acción\nRonda S3.R1", 41)
        assert not errores and "S2.R2 no consta" in lineas[1] and "s2_actores se queda en «en_curso»" in lineas[2] and "ninguna pregunta" in lineas[3], (errores, lineas)
        assert len(paso("evento: NOTA · sin tocar la ronda", 41)[1]) == 1, "el aviso es de lo que se acaba de guardar"
        assert not paso("evento: S2.R2 ✅ · dos perfiles\nsections.s2: completa\ncurrent_question_id: S2.Qa1\ncurrent_section: 3\n## Siguiente acción\nHueco de S2", 42)[0]
        assert leer(journal).endswith("· S2.R2 ✅ · dos perfiles\n"), "`sections.s2` es un campo, no la continuación del evento"
        assert (valores(sesion)["current_section"], valores(sesion)["s2_actores"]) == ("3", "completa"), "un hueco de una sección cerrada no la reabre"

        # Pegar session.md entero, con su evento, vale igual; lo que el script no conoce se conserva
        propio = leer(sesion).replace('riesgo: ""', 'riesgo: ""\nequipo:\n  - Ana\nturno: "tarde"').replace("## Ramas abiertas", "## Ramas abiertas (cerrar antes de avanzar)")
        sesion.write_text(propio.rstrip() + "\n\n## Notas de retomada\n- llamar al banco\n", encoding="utf-8")
        entera = "evento: S2.Qa1 ✅ · un turno por caja\n" + leer(sesion).split("## Notas")[0].replace('"S2.Qa1"', '"S3.R1"').replace("Hueco de S2", "¿Ronda S3.R1?").replace("tarde", "noche").replace("equipo:\n  - Ana\n", "")
        errores, lineas = paso(entera, 43)
        texto = leer(sesion)
        assert not errores and len(lineas) == 1 and "> ¿Ronda S3.R1?\n" in texto and 'turno: "noche"' in texto and "equipo:\n  - Ana\n" in texto, (errores, lineas, texto)
        assert texto.endswith("\n\n## Notas de retomada\n- llamar al banco\n") and texto.count("Este archivo es el CURSOR") == 1 and f"## Ramas abiertas (cerrar antes de avanzar)\n{SIN_RAMAS}\n" in texto, texto
        largos = leer(journal).count("\n")
        for _ in range(3):
            assert not paso("riesgo: no\ns3: completa", 44)[0]  # con S3.R1 por responder, la sección 3 sigue en curso
        assert leer(sesion) == texto.replace("10:43:00", "10:44:00").replace('riesgo: ""', 'riesgo: "no"') and leer(journal).count("\n") == largos, "guardar no acumula nada"

        # El cursor atrás: lo que avanza es un fallo; una nota, un aviso
        diario = leer(journal)
        for linea, codigo in (("- 2026-07-09T10:50:00Z · NOTA · x\n", 0), ("- 2026-07-09T10:50:00Z · S3.R1 ✅ · x\n", 1), ("- 2026-07-09T10:44:00Z · S3.R1 ✅ · x\n", 1), ("- 2026-07-09T10:50:00Z · CORTE · x", 1)):
            journal.write_text(diario + linea, encoding="utf-8")
            cod, salida = correr("comprobar", str(raiz))
            assert cod == codigo and ("quedado atrás" in salida or "S3.R1, que ya está respondida" in salida), (linea, salida)
            assert ("⚠" in retomar(memoria, memoria)) == bool(codigo), linea
        assert not paso("evento: S3.R1 ✅ · y\ncurrent_question_id: S3.R2\n## Siguiente acción\nRonda S3.R2", 52)[0], "tras guardar vuelve a estar al día"
        assert "· CORTE · x\n- 2026-07-09T10:52:00Z · S3.R1 ✅ · y\n" in leer(journal) and correr("comprobar", str(raiz))[0] == 0

        # Si se corta entre las dos escrituras, se nota, y repetir la orden lo arregla sin duplicar nada
        ronda, corte = "evento: S3.R2 ✅ · se cae aquí\ncurrent_question_id: S3.R3\n## Siguiente acción\nRonda S3.R3", minuto(52) + timedelta(seconds=30)
        with mock.patch.dict(globals(), escribir=mock.Mock(side_effect=OSError("disco lleno"))), contextlib.suppress(OSError):
            guardar(memoria, memoria, ronda, corte)
        assert valores(sesion)["current_question_id"] == "S3.R2" and "S3.R2, que ya está respondida" in correr("comprobar", str(raiz))[1]
        assert "ya estaba en el journal" in guardar(memoria, memoria, ronda, corte)[1][0] and leer(journal).count("se cae aquí") == 1 and correr("comprobar", str(raiz))[0] == 0

        # Cierre y emisión
        completas = "".join(f"{k}: completa\n" for k in SECCIONES)
        errores, lineas = paso(f"evento: S3.Q9 ✅ · z\n{completas}current_question_id: CIERRE.R1\n## Siguiente acción\n¿Contradicción A?", 53)
        assert not errores and len(lineas) == 1 and "cierre ✅✅✅✅✅✅" in lineas[0], ("responder S3.R3 por preguntas también vale", errores, lineas)
        assert "cierre ✅✅✅✅✅✅ · toca S3.Qa7" in paso("evento: CIERRE.R1 ✅ · gana la política\ncurrent_question_id: S3.Qa7\n## Siguiente acción\n¿Y el tope?", 54)[1][0], "en el cierre no se reabre"
        assert not paso("evento: S3.Qa7 ✅ · tope de 3\n## Siguiente acción\nRevisión final", 54)[0] and valores(sesion)["current_question_id"] == ""
        assert not paso("evento: EMIT · docs/spec/\nphase: emitido\n## Siguiente acción\nOfrecer la matriz de riesgo", 55)[0]
        assert correr("comprobar", str(raiz))[0] == 0 and "Fase: emitido" in correr("retomar", str(raiz))[1]
        (memoria / "adr" / "0001-cola.md").unlink()
        plan = "evento: NOTA · plan hecho\nglossary_terms: 40\ncurrent_question_id: PLANIFICADO\n## Siguiente acción\nOfrecer la matriz de riesgo"
        assert len(paso(plan, 56)[1]) == 1 and (valores(sesion)["glossary_terms"], valores(sesion)["adr_count"]) == ("2", "1"), "tras emitir mandan los artefactos"
        assert "falta el apartado" in paso("evento: S3.R9 · cambia el tope", 57)[0][0] and not paso("evento: EMIT · otra vez, tras un repaso", 57)[0]
        assert "matriz de riesgo" in apartado(leer_sesion(leer(sesion)), "accion"), "volver a emitir no cambia lo que toca"
        diario = leer(journal)
        for linea, codigo in (("NOTA · plan hecho", 0), ("S3.R9 · cambia el tope", 1), ("S3.R9 · cambia el tope\n- 2026-07-09T11:01:00Z · EMIT · otra vez", 0), ("EMIT · otra vez\n- 2026-07-09T11:01:00Z · S3.R9 · cambia el tope", 1)):
            journal.write_text(f"{diario}- 2026-07-09T11:00:00Z · {linea}\n", encoding="utf-8")
            assert correr("comprobar", str(raiz))[0] == codigo, f"con el spec emitido solo es un fallo lo decidido y sin emitir: {linea}"
        journal.write_text(diario + "- 2026-07-09T11:00:00Z · SEL · mode=re-spec-parcial\n", encoding="utf-8")
        assert correr("comprobar", str(raiz))[0] == 1, "otra entrevista empezada sin mover el cursor sí lo es"
        cod, salida = correr("retomar", str(raiz))
        assert cod == 0 and "Glosario: 2 términos · ADRs: 1" in salida and "Última decisión: SEL · mode=re-spec-parcial" in salida and ".specfounder/CONTEXT.draft.md 1 KB" in salida, salida
        assert f"últimas {ULTIMAS} de {len(entradas(leer(journal)))} entradas:\n- " in salida and salida.count("\n- 2026") == ULTIMAS, salida

        # La búsqueda hacia arriba no sale del repositorio ni llega a la carpeta personal
        (raiz / "otro" / ".git").mkdir(parents=True)
        assert raiz_proyecto(raiz / "otro") == raiz / "otro"
        with mock.patch.dict(os.environ, HOME=str(raiz), USERPROFILE=str(raiz)):
            assert raiz_proyecto(dentro) == dentro

    # Sesiones escritas a mano o por versiones anteriores
    vieja = '---\nspec_founder_version: "2.0.0"\ndomain: "software"   # x\nmethodology: "generic-sdd"\nproject_mode: "nuevo"\nproject_name: "Uno"\nproject_root: "/Users/x/uno"\nphase: "entrevista"\ncurrent_section: 3\ncurrent_question_id: "S3.Q1"\nupdated_at: "2026-07-01T10:00:00Z"\n%s---\n\n%s'
    for nombre, texto, pistas in (
            ("v2.0, sin journal", vieja % ("sections:\n  s1_vision: \"completa\"\n  s2_actores: \"completa\"\n  s3_elementos: \"completa\"\n  s4_estructura: \"pendiente\"\n  s5_forma: \"pendiente\"\n  s6_restricciones: \"pendiente\"\n",
                                          "# Sesión: Uno\n\n## Siguiente acción\n> ¿Q1?\n\n## Ramas abiertas\n- [ ] S3: x\n\n## Log de decisiones\n- S1.Q1 ✅\n"),
             ("- S1.Q1 ✅\n", "- [ ] S3: x\n", 'project_root: "."', '  s3_elementos: "en_curso"\n')),
            ("claves cortas y títulos de nivel 1", vieja % ("sections:\n  s1: completa\n  s2: completa\n  s3: en curso\n  s4: null\n  s5: pendiente\n  s6: pendiente\n", "# Siguiente acción\n¿Q1?\n\n# Ramas abiertas\n- S3: x\n"),
             ('  s3_elementos: "en_curso"\n  s4_estructura: "pendiente"\n', "# Siguiente acción\n> ¿Q2?\n", "# Ramas abiertas\n- S3: x\n")),
            ("sin secciones, con BOM y CRLF", "\ufeff" + (vieja % ("", "## Siguiente acción (lo PRIMERO)\n¿Q1?\n```\nsin cerrar\n")).replace("\n", "\r\n"),
             ('  s6_restricciones: "pendiente"\n', "## Siguiente acción (lo PRIMERO)\n> ¿Q2?\n", f"## Ramas abiertas\n{SIN_RAMAS}\n")),
            ("con un bloque de código", vieja % ("", "## Siguiente acción\n¿Q1?\n```\n# instalar\n```\n\n## Ramas abiertas\n- [ ] S3: x\n"), ("> ¿Q2?\n\n## Ramas abiertas\n- [ ] S3: x\n",)),
            ("con un bloque sin cerrar", vieja % ("", "## Siguiente acción\n¿Q1?\n```\ninstalar\n\n## Ramas abiertas\n- [ ] S3: x\n"), ("> ¿Q2?\n\n## Ramas abiertas\n- [ ] S3: x\n",))):
        with tempfile.TemporaryDirectory() as d:
            memoria = Path(d) / ".specfounder"
            memoria.mkdir()
            (memoria / "session.md").write_bytes(texto.encode("utf-8"))
            assert "▶️ Retomo aquí (S3.Q1):\n¿Q1?" in retomar(memoria, memoria), (nombre, retomar(memoria, memoria))
            assert ("⏳ Sección 3" in retomar(memoria, memoria)) == ("sections:" in texto), (nombre, "la sección que se está preguntando, en curso")
            assert ("session.md tiene además: Log de decisiones\n" in retomar(memoria, memoria) + "\n") == ("Log de" in texto), nombre
            errores, lineas = guardar(memoria, memoria, "evento: S3.Q1 ✅ · sí\ncurrent_question_id: S3.Q2\n## Siguiente acción\n¿Q2?", minuto(0))
            nuevo = leer(memoria / "session.md")
            assert not errores and "ahora es «.»" in lineas[1] and all(p in nuevo for p in pistas), (nombre, errores, lineas, nuevo)
            assert "created_at" not in nuevo and "session_id" not in nuevo and '""' not in nuevo and "instalar" not in nuevo, (nombre, nuevo)
            assert nuevo.count("iguiente acción") == 1 and comprobar(memoria, memoria) == ([], []), (nombre, nuevo, comprobar(memoria, memoria))
    with tempfile.TemporaryDirectory() as d:
        memoria, muchas = Path(d) / ".specfounder", "\n".join(["- x"] * MAX_LINEAS)
        memoria.mkdir()
        for accion, historico, avisa in ((muchas, "- x", False), ("¿Q1?", muchas, True)):
            (memoria / "session.md").write_text(vieja % ("", f"## Siguiente acción\n{accion}\n\n## Log\n{historico}\n"), encoding="utf-8")
            for avisos in (comprobar(memoria, memoria)[1], guardar(memoria, memoria, "riesgo: no", minuto(0))[1]):
                assert ("líneas sin contar la ronda" in "".join(avisos)) == avisa, avisos
    with tempfile.TemporaryDirectory() as d:
        memoria = Path(d) / ".specfounder"
        memoria.write_text("no es una carpeta", encoding="utf-8")
        cod, salida = correr("guardar", d, entrada="evento: NOTA · x")
        assert cod == 1 and "no se pudo leer o escribir" in salida, salida
        memoria.unlink()
        memoria.mkdir()
        (memoria / "session.md").write_text("# Sesión: Uno\nphase: entrevista\n", encoding="utf-8")
        errores, _ = guardar(memoria, memoria, "evento: NOTA · x", minuto(0))
        assert "no empieza por su cabecera" in errores[0] and not (memoria / "journal.md").exists(), "sin cabecera no se adivina ni se pisa"
        (memoria / "session.md").write_text("", encoding="utf-8")
        errores, lineas = guardar(memoria, memoria, "evento: SEL · custom\ndomain: novela\nproject_mode: glosario-urgente\nphase: entrevista\n## Siguiente acción\n¿Términos?", minuto(0))
        assert not errores and valores(memoria / "session.md")["methodology"] == "creative-bible" and comprobar(memoria, memoria) == ([], []), (errores, comprobar(memoria, memoria))
        assert "Tramas y Subtramas" in retomar(memoria, memoria)
    with tempfile.TemporaryDirectory() as d:
        memoria, nota = Path(d) / ".specfounder", "evento: NOTA · plan corto x, completo"
        assert correr("guardar", d, entrada=nota)[0] == 0 and "(ya estaba)" in correr("guardar", d, entrada=nota)[1]
        assert [f.name for f in memoria.iterdir()] == ["journal.md"] and leer(memoria / "journal.md").count("plan corto x") == 1, "una nota no abre una entrevista"
        assert "falta el apartado" in correr("guardar", d, entrada="evento: SEL · domain=software\ndomain: software")[1], "la primera respuesta sí"

    # Un programa: lo común en la raíz y una sesión por módulo
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
        memoria = Path(d).resolve() / ".specfounder"
        for orden in (("iniciar", "ERP", d), ("nuevo", "clientes", "Clientes", d), ("nuevo", "facturas", "Facturas", d)):
            assert programa_mod.main(["programa.py", *orden]) == 0
        errores, lineas = guardar(memoria, memoria, "evento: SEL · programa\nevento: CORTE · lo común, cerrado\ndomain: software\nmethodology: generic-sdd\nproject_mode: nuevo\nscope: programa\nphase: emitido\n## Siguiente acción\nElegir módulo", minuto(0))
        assert not errores and len(lineas) == 1 and "emitido ✅✅✅✅✅✅ ·" in lineas[0], (errores, lineas)
        assert "programa.py siguiente" in correr("retomar", d)[1] and "no tiene sesión" in correr("guardar", d, "--modulo", "clientes", entrada="evento: NOTA · x")[1]
        assert programa_mod.main(["programa.py", "abrir", "clientes", d]) == 0
        (memoria / "CONTEXT.draft.md").write_text("**Caja**: x\n", encoding="utf-8")
        lote = "evento: S1.LOTE ✅ · confirmado\ncurrent_question_id: S1.R2\n## Siguiente acción\nRonda S1.R2"
        assert "añade `--modulo ID` (en curso: clientes)" in correr("guardar", d, entrada=lote)[1]
        cod, salida = correr("guardar", d, "--modulo", "clientes", entrada=lote)
        assert cod == 0 and "toca S1.R2 · glosario 1" in salida and "S1.LOTE" not in leer(memoria / "journal.md") and "S1.LOTE ✅" in leer(memoria / "modulos/clientes/journal.md"), salida
        cod, salida = correr("retomar", d)
        assert cod == 0 and "un solo módulo en curso: clientes" in salida and "Ronda S1.R2" in salida and "modulos/clientes/MODULO.md" in salida, salida
        assert programa_mod.main(["programa.py", "abrir", "facturas", d]) == 0 and "en curso: clientes, facturas" in correr("retomar", d)[1]
        diario = memoria / "modulos/clientes/journal.md"
        diario.write_text(leer(diario) + "- 2999-01-01T00:00:00Z · S1.R2 ✅ · x\n", encoding="utf-8")
        cod, salida = correr("comprobar", d)
        assert cod == 1 and "✗ clientes: session.md se ha quedado atrás" in salida and correr("comprobar", d, "--modulo", "facturas")[0] == 0, salida
    print("✓ self-test OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
