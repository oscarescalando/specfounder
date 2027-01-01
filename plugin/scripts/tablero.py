#!/usr/bin/env python3
"""tablero.py — Tablero vivo de SpecFounder.

Mantiene .specfounder/TABLERO.md: plan, trabajo delegado, consultas,
pendientes y notas de la sesión en curso. Lo alimentan los hooks de
Claude Code (subcomando `hook`) sin gastar tokens. Al hilo solo le habla para
controlar el contexto (aviso al acercarse al corte, orden de cortar al pasarlo
y releer el disco tras una compactación) y si la última respuesta del usuario
no ha llegado a disco. Solo biblioteca estándar. Instalado por
scripts/install-claude-code.sh junto con el cableado de hooks.

Uso:
  tablero.py hook                  lee el evento del hook por stdin (solo imprime los avisos al hilo)
  tablero.py ver [--seguir]        muestra el tablero en la terminal
  tablero.py nota "texto"          agrega una nota
  tablero.py pendiente "texto"     agrega un pendiente
  tablero.py hecho N               marca el pendiente N como resuelto
  tablero.py fase "texto"          fija la fase actual del flujo
  tablero.py datos                 volcado compacto para el agente cronista
  tablero.py resumen "texto"       guarda el resumen narrativo (lo escribe el cronista)
  tablero.py limpiar               archiva lo resuelto y reinicia la actividad
  tablero.py --self-test
"""
import fcntl
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

MAX_CONSULTAS = 15
MAX_EVENTOS = 12
MAX_ARCHIVOS = 8
MAX_AGENTES = 12
MAX_NOTAS = 30
MAX_VIGILADAS = 5  # sesiones de Claude de las que se recuerda si han guardado
MAX_TURNOS_AGENTE, MAX_TOKENS_AGENTE = 60, 10_000_000
# Corte del contexto (<corte_por_fase> del coordinator): 65 % de la ventana del modelo, con tope en 150k
# aunque quepa más. Deja margen para guardar y cerrar antes del 70 %. El aviso llega a tres cuartos del corte.
VENTANA_POR_DEFECTO, PARTE_VENTANA, TOPE_CORTE, PARTE_AVISO = 200_000, 0.65, 150_000, 0.75

ESTADOS_PLAN = {
    "pending": "pendiente",
    "in_progress": "en_curso",
    "completed": "hecho",
    "pendiente": "pendiente",
    "en_curso": "en_curso",
    "hecho": "hecho",
}


def raiz(payload=None):
    base = os.environ.get("CLAUDE_PROJECT_DIR") or (payload or {}).get("cwd")
    if base and Path(base).is_dir():
        return Path(base)
    return Path.cwd()


def rutas(payload=None):
    memoria = raiz(payload) / ".specfounder"
    return memoria, memoria / ".tablero.json", memoria / "TABLERO.md"


def ahora():
    return time.strftime("%H:%M")


def corto(texto, n=140):
    texto = " ".join(str(texto or "").split())
    return texto if len(texto) <= n else texto[: n - 1] + "…"


def estado_vacio():
    return {
        "sesion": "",
        "inicio": ahora(),
        "actualizado": ahora(),
        "fase": "",
        "solicitud": "",
        "estado": "en pausa",
        "plan": [],
        "agentes": [],
        "consultas": [],
        "pendientes": [],
        "notas": [],
        "archivos": [],
        "eventos": [],
        "resumen": None,
        "contexto": 0,
        "ventana": 0,
        "avisado": "",
        "guardado": {},
        "seq": 0,
    }


def mutar(fn, payload=None):
    """Lee, modifica y vuelve a escribir el estado bajo candado de archivo."""
    memoria, f_estado, f_md = rutas(payload)
    memoria.mkdir(parents=True, exist_ok=True)
    with open(memoria / ".tablero.lock", "w") as candado:
        fcntl.flock(candado, fcntl.LOCK_EX)
        try:
            estado = json.loads(f_estado.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            estado = estado_vacio()
        for clave, valor in estado_vacio().items():
            estado.setdefault(clave, valor)
        resultado = fn(estado)
        estado["actualizado"] = ahora()
        for f, contenido in (
            (f_estado, json.dumps(estado, ensure_ascii=False, indent=1)),
            (f_md, render(estado, raiz(payload).name)),
        ):
            tmp = f.with_suffix(f.suffix + ".tmp")
            tmp.write_text(contenido, encoding="utf-8")
            os.replace(tmp, f)
        return resultado


def corte(estado):
    """Tokens a partir de los cuales hay que cerrar la sesión."""
    fijo = os.environ.get("SPECFOUNDER_UMBRAL_CONTEXTO", "")
    if fijo.isdigit() and int(fijo):
        return int(fijo)
    return min(int((estado.get("ventana") or VENTANA_POR_DEFECTO) * PARTE_VENTANA), TOPE_CORTE)


def cola(ruta):
    """Las últimas líneas de la transcripción; [] si no se puede leer."""
    try:
        with open(ruta, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 600_000))
            return f.read().decode("utf-8", errors="replace").split("\n")
    except (OSError, TypeError):
        return []


def contexto_actual(ruta):
    """Tokens de contexto del último turno, leídos de la cola de la transcripción. 0 si acaba de compactarse."""
    for linea in reversed(cola(ruta)):
        if '"compact_boundary"' in linea:
            try:
                if json.loads(linea).get("subtype") == "compact_boundary":
                    return 0  # lo anterior ya no está en el contexto
            except ValueError:
                pass
        if '"usage"' not in linea:
            continue
        try:
            d = json.loads(linea)
        except ValueError:
            continue
        uso = (d.get("message") or {}).get("usage") if isinstance(d.get("message"), dict) else None
        if d.get("type") == "assistant" and uso and not d.get("isSidechain"):
            return sum(int(uso.get(k) or 0) for k in
                       ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return 0


def costo_agente(ruta):
    """(turnos, tokens de entrada sumados) de la transcripción de un sub-agente."""
    vistos = {}
    try:
        with open(ruta, encoding="utf-8", errors="replace") as f:
            for linea in f:
                if '"usage"' not in linea:
                    continue
                try:
                    msg = json.loads(linea).get("message") or {}
                except ValueError:
                    continue
                uso = msg.get("usage") or {}
                ctx = sum(int(uso.get(k) or 0) for k in
                          ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                vistos[msg.get("id")] = max(vistos.get(msg.get("id"), 0), ctx)
    except (OSError, TypeError):
        return 0, 0
    return len(vistos), sum(vistos.values())


def evento(estado, texto):
    estado["eventos"].append({"ts": ahora(), "texto": corto(texto, 110)})
    del estado["eventos"][:-MAX_EVENTOS]


# ---------- render ----------

ICONO_ESTADO = {
    "trabajando": "🟢 trabajando",
    "esperando tu respuesta": "🟡 esperando tu respuesta",
    "turno terminado": "⚪ turno terminado — te toca",
    "en pausa": "⚪ en pausa",
}


def render(e, proyecto):
    s = [f"# Tablero — {proyecto}", ""]
    s.append(f"_Actualizado {e['actualizado']} · sesión desde {e['inicio']}_")
    s += ["", "## Ahora", ""]
    s.append(f"- **Estado:** {ICONO_ESTADO.get(e['estado'], e['estado'])}")
    if e["fase"]:
        s.append(f"- **Fase:** {e['fase']}")
    if e["solicitud"]:
        s.append(f"- **Última solicitud:** {e['solicitud']}")
    if e.get("contexto"):
        miles = round(e["contexto"] / 1000)
        tope = round(corte(e) / 1000)
        if e["contexto"] >= corte(e):
            s.append(f"- **Contexto:** ⚠ {miles}k tokens (corte en {tope}k) — escribe `/clear` y después `/retomar`: no se pierde nada")
        else:
            s.append(f"- **Contexto:** {miles}k tokens (corte en {tope}k)")

    if e["plan"]:
        hechos = sum(1 for p in e["plan"] if p["estado"] == "hecho")
        s += ["", f"## Plan ({hechos}/{len(e['plan'])})", ""]
        for p in e["plan"]:
            if p["estado"] == "hecho":
                s.append(f"- [x] {p['texto']}")
            elif p["estado"] == "en_curso":
                s.append(f"- [ ] **▶ {p['texto']}**")
            else:
                s.append(f"- [ ] {p['texto']}")

    if e["agentes"]:
        s += ["", "## Trabajo delegado", "", "| Agente | Tarea | Estado | Costo |", "|---|---|---|---|"]
        for a in e["agentes"]:
            marca = {"en_curso": "⏳ en curso", "hecho": "✅ listo"}.get(a["estado"], a["estado"])
            hora = a.get("fin") or a.get("inicio", "")
            tarea = a["desc"].replace("|", "/")
            s.append(f"| {a['tipo']} | {tarea} | {marca} {hora} | {a.get('costo', '')} |")

    if e["consultas"]:
        s += ["", "## Consultas", ""]
        for c in e["consultas"]:
            resp = c["respuesta"] if c.get("respuesta") else "⏳ sin responder"
            s.append(f"- {c['ts']} **{c['pregunta']}** → {resp}")

    abiertos = [p for p in e["pendientes"] if not p["hecho"]]
    cerrados = [p for p in e["pendientes"] if p["hecho"]]
    if e["pendientes"]:
        s += ["", f"## Pendientes ({len(abiertos)} sin resolver)", ""]
        for p in abiertos:
            s.append(f"- [ ] **P{p['n']}** · {p['texto']}")
        for p in cerrados:
            s.append(f"- [x] P{p['n']} · {p['texto']}")

    if e["notas"]:
        s += ["", "## Notas", ""]
        for n in e["notas"]:
            s.append(f"- {n['ts']} {n['texto']}")

    if e["archivos"]:
        s += ["", "## Archivos tocados", ""]
        s += [f"- `{a}`" for a in e["archivos"]]

    if e["eventos"]:
        s += ["", "## Actividad reciente", ""]
        s += [f"- {v['ts']} {v['texto']}" for v in reversed(e["eventos"])]

    if e.get("resumen"):
        s += ["", f"## Resumen ({e['resumen']['ts']})", "", e["resumen"]["texto"]]

    return "\n".join(s) + "\n"


# ---------- hooks ----------


def aplicar_plan(estado, nombre, entrada, respuesta):
    plan = estado["plan"]
    if nombre == "TodoWrite":
        estado["plan"] = [
            {"id": str(i + 1), "texto": corto(t.get("content"), 90),
             "estado": ESTADOS_PLAN.get(t.get("status"), "pendiente")}
            for i, t in enumerate(entrada.get("todos") or [])
        ]
    elif nombre.endswith("update_plan"):
        if entrada.get("items"):
            estado["plan"] = [
                {"id": str(i + 1), "texto": corto(t.get("content"), 90),
                 "estado": ESTADOS_PLAN.get(t.get("status"), "pendiente")}
                for i, t in enumerate(entrada["items"])
            ]
            return
        for n in entrada.get("done") or []:
            if 1 <= int(n) <= len(plan):
                plan[int(n) - 1]["estado"] = "hecho"
        if entrada.get("advance"):
            for p in plan:
                if p["estado"] == "en_curso":
                    p["estado"] = "hecho"
            for p in plan:
                if p["estado"] == "pendiente":
                    p["estado"] = "en_curso"
                    break
        inicio = entrada.get("start")
        if inicio and 1 <= int(inicio) <= len(plan):
            plan[int(inicio) - 1]["estado"] = "en_curso"
    elif nombre == "TaskCreate":
        ident = ""
        if isinstance(respuesta, dict):
            ident = str((respuesta.get("task") or {}).get("id") or respuesta.get("id") or "")
        plan.append({"id": ident or str(len(plan) + 1),
                     "texto": corto(entrada.get("subject") or entrada.get("description"), 90),
                     "estado": "pendiente"})
    elif nombre == "TaskUpdate":
        ident = str(entrada.get("taskId") or entrada.get("id") or "")
        for p in list(plan):
            if p["id"] == ident:
                if entrada.get("status") == "deleted":
                    plan.remove(p)
                elif entrada.get("status"):
                    p["estado"] = ESTADOS_PLAN.get(entrada["status"], p["estado"])
                if entrada.get("subject"):
                    p["texto"] = corto(entrada["subject"], 90)


def texto_respuesta(respuesta):
    if isinstance(respuesta, dict):
        r = respuesta.get("answers")
        if isinstance(r, dict) and r:
            return corto(" · ".join(str(v) for v in r.values()), 160)
        for clave in ("answer", "result", "content"):
            if respuesta.get(clave):
                return corto(respuesta[clave], 160)
    return corto(respuesta, 160) if respuesta else "respondida"


SI_CONDUCES = "Si esta sesión conduce SpecFounder: "


def aviso_contexto(e, ev):
    """Lo que debe saber el hilo sobre su contexto, o "" si no toca decir nada."""
    ctx, tope = e.get("contexto") or 0, corte(e)
    medida = f"[SpecFounder] Contexto: {ctx // 1000}k tokens; el corte está en {tope // 1000}k. "
    if ctx >= tope:
        if ev == "UserPromptSubmit":  # en cada respuesta, hasta que se corte
            e["avisado"] = "corte"
            return (medida + SI_CONDUCES + "corta en este turno. Guarda la respuesta del usuario (sf-checkpoint), deja la ronda "
                    "siguiente escrita literal en «Siguiente acción» y despídete con el corte (`/clear` y `/retomar`), sin "
                    "preguntar nada más. Si ya no queda nada que preguntar y solo faltan scripts (validar, emitir), termínalos antes "
                    "de cortar. Si ya se lo dijiste y prefiere seguir aquí, respétalo.")
        if e.get("avisado") != "corte":  # a mitad de un turno largo: una vez
            e["avisado"] = "corte"
            return (medida + SI_CONDUCES + "termina solo el paso en curso, guárdalo en disco y corta. Lo que falte y no necesite "
                    "al usuario, a un sub-agente con encargo acotado.")
    elif ctx >= tope * PARTE_AVISO and not e.get("avisado"):
        e["avisado"] = "aviso"
        return (medida + SI_CONDUCES + "queda margen para unas rondas. Sigue con la entrevista, sin abrir archivos grandes en el "
                "hilo (delega la lectura). No cortes todavía, salvo que termine la entrevista: el cierre va en sesión nueva. "
                "Si esta ya es la sesión del cierre, sigue hasta acabarlo.")
    return ""


def orden_sesion(payload):
    """`sesion.py`, escrito igual que en las skills: así vale el permiso que el usuario ya haya dado."""
    ruta = Path(os.path.abspath(__file__)).parent / "sesion.py"
    try:
        return f"python3 {ruta.relative_to(os.path.abspath(raiz(payload))).as_posix()}"
    except ValueError:
        return f'python3 "{ruta}"'


TRAS_COMPACTAR = (
    "[SpecFounder] El contexto se ha compactado y el resumen puede tener huecos o errores. " + SI_CONDUCES +
    "antes de seguir, relee de disco el `session.md` en curso y el final de su `journal.md`; los trae `{} retomar` (con "
    "`--modulo ID` si es de un módulo). Manda el disco: lo que solo esté en el resumen no está decidido; confírmalo con el "
    "usuario. Guarda lo pendiente y corta en la próxima ronda.")
AL_COMPACTAR = (
    "Si la sesión conduce SpecFounder, las decisiones ya están en `.specfounder/`: no las reconstruyas en el resumen. Incluye la "
    "ruta del `session.md` en curso, copia literal la última respuesta del usuario que aún no esté guardada y di qué paso estaba a medias.")


def hay_sesion(payload=None):
    """El proyecto tiene una sesión de SpecFounder guardada, no solo un tablero."""
    memoria = rutas(payload)[0]
    return any((memoria / f).is_file() for f in ("session.md", "PROGRAMA.md"))


# ---------- aviso de guardado ----------

SKILLS_DE_SESION = ("sf-resume", "sf-checkpoint", "sf-domain", "sf-solicitud", "sf-brief", "sf-vision", "sf-map")
CONDUCIR = re.compile(r"/(?:specfounder:)?(?:iniciar|retomar)(?:\s|$)")
ORDEN = re.compile(r"/[\w:-]+(?:\s|$)")  # una orden del usuario, no una respuesta


def carpetas(memoria):
    """Donde puede haber una sesión: la raíz y cada módulo."""
    return [memoria, *(memoria / "modulos").glob("*/")]


def entrevista_abierta(memoria):
    """Queda alguna session.md sin emitir."""
    for c in carpetas(memoria):
        try:
            texto = (c / "session.md").read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not re.search(r"^phase:\s*[\"']?emitido", texto, flags=re.MULTILINE):
            return True
    return False


def firmas(memoria):
    """Fecha y tamaño de cada session.md y journal.md: si cambian, se ha guardado algo."""
    r = {}
    for c in carpetas(memoria):
        for nombre in ("session.md", "journal.md"):
            try:
                st = (c / nombre).stat()
            except OSError:
                continue
            r[f"{c.name}/{nombre}"] = [st.st_mtime_ns, st.st_size]
    return r


def lleva_la_sesion(ruta, han_cambiado):
    """La transcripción muestra que este hilo usa sesion.py o, si los archivos han cambiado, que los escribe él."""
    busca = re.compile(r"sesion\.py\W+(?:guardar|retomar)\b" + (r"|\b(?:session|journal)\.md\b" if han_cambiado else ""))
    for linea in cola(ruta):
        if '"tool_use"' not in linea or not busca.search(linea):
            continue
        try:
            contenido = (json.loads(linea).get("message") or {}).get("content") or []
        except (ValueError, AttributeError):
            continue
        for b in contenido:
            if isinstance(b, dict) and b.get("name") in ("Bash", "Write", "Edit"):
                hecho = b.get("input") or {}
                if busca.search(str(hecho.get("command") or hecho.get("file_path") or "")):
                    return True
    return False


def aviso_guardado(e, payload):
    """Lo que debe saber el hilo si la última respuesta del usuario no ha llegado a disco, o "".

    Solo habla a la sesión de Claude que lleva la entrevista. Frena una vez por descuido: antes de abrir otra consulta o,
    si es seguro que falta algo, al terminar el turno. Lo demás es una nota junto a la siguiente respuesta del usuario.
    """
    ev, consulta = payload.get("hook_event_name", ""), payload.get("tool_name") == "AskUserQuestion"
    memoria, vigiladas, sid = rutas(payload)[0], e["guardado"], payload.get("session_id", "")
    g = vigiladas.pop(sid, None) or {"conduce": False, "firmas": {}, "falta": "", "racha": 0, "frenado": False, "dicho": False}
    if not entrevista_abierta(memoria):
        return ""
    vigiladas[sid] = g
    for antigua in list(vigiladas)[:-MAX_VIGILADAS]:
        del vigiladas[antigua]
    prompt = str(payload.get("prompt") or "").lstrip()
    skill = str((payload.get("tool_input") or {}).get("skill") or "").split(":")[-1]
    if not g["conduce"] and (ev == "UserPromptSubmit" and CONDUCIR.match(prompt) or ev == "PostToolUse" and skill in SKILLS_DE_SESION):
        g.update(conduce=True, falta="", racha=0)  # empieza ahora: lo que ha pedido el usuario no era una respuesta
    responde = ev == "UserPromptSubmit" or consulta and ev == "PostToolUse"
    if not (responde or ev == "Stop" or consulta and ev == "PreToolUse"):
        return ""

    hay, texto = firmas(memoria), ""
    han_cambiado = {k.split("/")[1] for k in hay if hay[k] != g["firmas"].get(k)} if g["falta"] else set()
    if not g["conduce"] and lleva_la_sesion(payload.get("transcript_path"), han_cambiado):
        g.update({"conduce": True} if han_cambiado else {"conduce": True, "falta": "", "racha": 0})
    if "session.md" in han_cambiado:
        g.update(falta="", racha=0, frenado=False)
    if g["falta"] and g["conduce"] and not g["dicho"]:
        atras = "journal.md" in han_cambiado
        seguro = atras or g["falta"] == "consulta" or g["racha"] > 1 and "?" in str(payload.get("last_assistant_message") or "")
        if responde or not g["frenado"] and not payload.get("stop_hook_active") and (seguro or ev == "PreToolUse"):
            g.update(dicho=True, frenado=g["frenado"] or not responde)
            orden = orden_sesion(payload) + " guardar"
            if atras:
                texto = (f"journal.md ha crecido desde la {'respuesta anterior' if responde else 'última respuesta'} del usuario y "
                         f"session.md no: al retomar se volvería a preguntar lo ya respondido. Se pone al día con `{orden}`, sin "
                         "`evento:` si su línea ya está en el journal. ")
                texto += ("Hazlo al guardar esta respuesta, antes de preguntar lo siguiente." if responde else
                          "Hazlo y repite la pregunta." if ev == "PreToolUse" else
                          "Lo que has escrito sigue a la vista del usuario: hazlo y termina sin repetirlo.")
            else:
                texto = (f"La {'respuesta anterior' if responde else 'última respuesta'} del usuario no está en disco: ni session.md "
                         f"ni journal.md han cambiado desde entonces. Se guarda con `{orden}` (formato en sf-checkpoint). ")
                texto += ("Guárdala junto con esta, antes de preguntar lo siguiente. Si no decidía nada, sigue." if responde else
                          "Guárdala y repite la pregunta; si no decidía nada, repítela sin guardar." if ev == "PreToolUse" else
                          "Lo que has escrito sigue a la vista del usuario: guárdala y termina sin repetirlo. Si no decidía nada, termina.")
            texto = "[SpecFounder] " + texto
    if responde:
        orden_suya = ev == "UserPromptSubmit" and bool(ORDEN.match(prompt))
        g.update(firmas=hay, falta="" if orden_suya else "consulta" if consulta else "texto",
                 racha=g["racha"] + (not orden_suya), dicho=False)
    return texto


# ---------- entrada de los hooks ----------


def procesar_hook(payload):
    """Actualiza el tablero y devuelve el texto que debe leer el hilo (casi siempre, "")."""
    ev = payload.get("hook_event_name", "")
    nombre = payload.get("tool_name", "")
    entrada = payload.get("tool_input") or {}
    respuesta = payload.get("tool_response")
    if not rutas(payload)[0].is_dir():
        return ""  # sin sesión de SpecFounder no hay tablero: el plugin también corre en proyectos ajenos
    if ev == "PreCompact":
        return AL_COMPACTAR if hay_sesion(payload) else ""
    del_hilo = not payload.get("agent_id")  # los sub-agentes tienen su propio contexto

    huella = hashlib.sha1(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]

    def fn(e):
        # El mismo evento puede llegar dos veces (hooks del proyecto + los del plugin): se cuenta una.
        previo = e.get("_hook") or {}
        if previo.get("h") == huella and time.time() - previo.get("t", 0) < 3:
            return ""
        e["_hook"] = {"h": huella, "t": time.time()}
        ventana = (payload.get("context_window") or {}).get("context_window_size")
        if del_hilo and isinstance(ventana, int) and ventana > 0:
            e["ventana"] = ventana
        sin_guardar = aviso_guardado(e, payload) if del_hilo and hay_sesion(payload) else ""
        if sin_guardar and ev == "PreToolUse":
            return sin_guardar  # la consulta no llega a abrirse
        if ev == "SessionStart":
            if payload.get("source") in ("startup", "clear") or not e["sesion"]:
                e["sesion"] = payload.get("session_id", "")
                e["inicio"] = ahora()
                e["plan"], e["archivos"], e["eventos"] = [], [], []
                e["consultas"] = [c for c in e["consultas"] if not c.get("respuesta")]
                e["agentes"] = []
                e["solicitud"] = ""
                e["contexto"], e["ventana"], e["avisado"] = 0, 0, ""
            e["estado"] = "en pausa"
            if payload.get("source") == "compact":
                e["contexto"], e["avisado"] = 0, ""
                evento(e, "contexto compactado")
                return TRAS_COMPACTAR.format(orden_sesion(payload)) if hay_sesion(payload) else ""
            evento(e, "sesión iniciada" if payload.get("source") != "resume" else "sesión retomada")
        elif ev == "UserPromptSubmit":
            e["estado"] = "trabajando"
            e["solicitud"] = corto(payload.get("prompt"), 160)
            evento(e, "nueva solicitud del usuario")
        elif ev == "Stop":
            e["contexto"] = contexto_actual(payload.get("transcript_path"))
            if sin_guardar:
                return sin_guardar  # el turno sigue
            if e["estado"] != "esperando tu respuesta":
                e["estado"] = "turno terminado"
        elif ev == "SubagentStop":
            tipo = payload.get("agent_type") or payload.get("subagent_type")
            vivos = [a for a in e["agentes"] if a["estado"] == "en_curso"]
            elegido = next((a for a in vivos if a["tipo"] == tipo), vivos[0] if vivos else None)
            if elegido:
                elegido["estado"], elegido["fin"] = "hecho", ahora()
                turnos, tokens = costo_agente(payload.get("agent_transcript_path"))
                if turnos:
                    cuanto = f"{tokens / 1e6:.1f}M" if tokens >= 1e6 else f"{tokens / 1e3:.0f}k"
                    elegido["costo"] = f"{turnos} turnos · {cuanto}"
                    if turnos > MAX_TURNOS_AGENTE or tokens > MAX_TOKENS_AGENTE:
                        elegido["costo"] = "⚠ " + elegido["costo"] + " (tarea demasiado grande: partirla)"
                evento(e, f"terminó {elegido['tipo']}: {elegido['desc']}")
        elif ev == "PreToolUse":
            e["estado"] = "trabajando"
            if nombre in ("Agent", "Task"):
                e["agentes"].append({
                    "tipo": entrada.get("subagent_type") or "general",
                    "desc": corto(entrada.get("description") or entrada.get("prompt"), 70),
                    "estado": "en_curso", "inicio": ahora(),
                })
                del e["agentes"][:-MAX_AGENTES]
                evento(e, f"delegado a {e['agentes'][-1]['tipo']}: {e['agentes'][-1]['desc']}")
            elif nombre == "AskUserQuestion":
                for q in entrada.get("questions") or []:
                    e["consultas"].append({"ts": ahora(), "pregunta": corto(q.get("question"), 160),
                                           "respuesta": ""})
                del e["consultas"][:-MAX_CONSULTAS]
                e["estado"] = "esperando tu respuesta"
        elif ev == "PostToolUse":
            if nombre == "AskUserQuestion":
                r = texto_respuesta(respuesta)
                for c in e["consultas"]:
                    if not c.get("respuesta"):
                        c["respuesta"] = r
                e["estado"] = "trabajando"
                evento(e, "consulta respondida")
            elif nombre == "Skill":
                evento(e, f"skill {entrada.get('skill', '?')}")
            elif nombre in ("Write", "Edit", "NotebookEdit"):
                ruta = entrada.get("file_path") or entrada.get("notebook_path") or ""
                try:
                    ruta = str(Path(ruta).resolve().relative_to(raiz(payload).resolve()))
                except ValueError:
                    pass
                if ruta and not ruta.endswith(("TABLERO.md", ".tablero.json")):
                    if ruta in e["archivos"]:
                        e["archivos"].remove(ruta)
                    e["archivos"].append(ruta)
                    del e["archivos"][:-MAX_ARCHIVOS]
            elif nombre in ("TodoWrite", "TaskCreate", "TaskUpdate") or nombre.endswith("update_plan"):
                aplicar_plan(e, nombre, entrada, respuesta)
        if del_hilo and ev in ("UserPromptSubmit", "PostToolUse"):
            e["contexto"] = contexto_actual(payload.get("transcript_path"))
            return "\n".join(filter(None, (sin_guardar, aviso_contexto(e, ev)))) if hay_sesion(payload) else ""
        return ""

    return mutar(fn, payload) or ""


def salida_hook(ev, texto):
    """PreCompact toma el texto plano como instrucciones del resumen; PreToolUse frena la herramienta con él; los demás lo
    añaden al contexto (y Stop, además, no termina el turno)."""
    if not texto or ev == "PreCompact":
        return texto
    como = {"permissionDecision": "deny", "permissionDecisionReason": texto} if ev == "PreToolUse" else {"additionalContext": texto}
    return json.dumps({"hookSpecificOutput": {"hookEventName": ev, **como}}, ensure_ascii=False)


# ---------- CLI ----------


def cmd_ver(seguir):
    _, _, f_md = rutas()
    while True:
        texto = f_md.read_text(encoding="utf-8") if f_md.exists() else "Tablero vacío: aún no hay actividad.\n"
        if seguir:
            sys.stdout.write("\033[2J\033[H")
        sys.stdout.write(texto)
        sys.stdout.flush()
        if not seguir:
            return
        time.sleep(2)


def cmd_datos():
    _, f_estado, _ = rutas()
    try:
        e = json.loads(f_estado.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("{}")
        return
    for interno in ("resumen", "seq", "_hook", "sesion", "guardado"):
        e.pop(interno, None)
    print(json.dumps(e, ensure_ascii=False, separators=(",", ":")))


def probar_aviso_guardado(proyecto) -> None:
    memoria, hilos = proyecto / ".specfounder", {}
    modulo = memoria / "modulos" / "caja"
    modulo.mkdir(parents=True)
    os.environ["CLAUDE_PROJECT_DIR"] = str(proyecto)
    n = 0

    def pasa(sid, ev, tool="", **mas):
        nonlocal n
        n += 1
        hilo = hilos.setdefault(sid, proyecto / f"{sid}.jsonl")
        return procesar_hook({"hook_event_name": ev, "tool_name": tool, "session_id": sid, "transcript_path": str(hilo), "n": n, **mas})

    def guarda(*archivos, en=memoria, fase="entrevista"):
        for a in archivos:
            (en / a).write_text(f'---\nphase: "{fase}"\n---\n{"x" * n}\n', encoding="utf-8")

    def ordena(sid, herramienta, **entrada):
        with hilos[sid].open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": herramienta, "input": entrada}]}}) + "\n")

    def dice(sid, texto):
        return pasa(sid, "UserPromptSubmit", prompt=texto)

    def pregunta(sid):
        return pasa(sid, "PreToolUse", "AskUserQuestion", tool_input={"questions": [{"question": "¿a o b?"}]})

    def elige(sid):
        return pasa(sid, "PostToolUse", "AskUserQuestion", tool_response={"answers": {"x": "a"}})

    def termina(sid, texto="¿Y ahora?", **mas):
        return pasa(sid, "Stop", last_assistant_message=texto, **mas)

    guarda("session.md", "journal.md")
    # Lo que se elige en una consulta y no se guarda: se frena una vez, antes de la consulta siguiente o al terminar
    assert dice("a", "/specfounder:retomar") == "" and pregunta("a") == "" and elige("a") == ""
    freno = pregunta("a")
    assert "ni session.md ni journal.md" in freno and "repite la pregunta" in freno and pregunta("a") == "", freno
    e = json.loads((memoria / ".tablero.json").read_text(encoding="utf-8"))
    assert len(e["consultas"]) == 2, "la consulta frenada no cuenta como hecha"
    assert elige("a") == "" and pregunta("a") == "", "hasta que se guarde algo no se vuelve a frenar"
    n += 1
    guarda("session.md", "journal.md")
    assert elige("a") == "" and termina("a", stop_hook_active=True) == "" and "termina sin repetirlo" in termina("a") and termina("a") == ""
    # Lo que se escribe puede no ser una respuesta: primero, solo una nota con el mensaje siguiente
    n += 1
    guarda("session.md", "journal.md")
    assert dice("a", "1a, 2b") == "" and termina("a") == ""
    assert "La respuesta anterior del usuario no está en disco" in dice("a", "3c") and termina("a", "Hecho.") == "" and "última respuesta" in termina("a")
    # Escribir solo el journal es el descuido típico
    n += 1
    guarda("session.md", "journal.md")
    assert dice("a", "4d") == ""
    guarda("journal.md")
    assert "journal.md ha crecido" in termina("a", "Anotado.") and termina("a", stop_hook_active=True) == ""
    guarda("session.md")
    assert dice("a", "5e") == "", "ya está al día"
    guarda("session.md", "journal.md")
    assert pregunta("a") == "" and pasa("a", "PreToolUse", "AskUserQuestion", agent_id="s") == ""

    # Otra conversación en el mismo proyecto no tiene nada que guardar, aunque esta escriba
    assert dice("b", "arregla el CSS") == ""
    guarda("journal.md")
    assert termina("b") == "" and pregunta("b") == "" and elige("b") == "" and termina("b") == ""
    # Una que empieza sin comando se reconoce por lo que hace: escribir el journal, o retomar con sesion.py
    assert dice("c", "la caja es por turno") == ""
    ordena("c", "Bash", command="cat >> .specfounder/journal.md <<'X'")
    assert termina("c") == "", "si nada ha cambiado, no es prueba de nada"
    assert dice("c", "y por cajero") == ""
    guarda("journal.md")
    assert "journal.md ha crecido" in termina("c")
    assert dice("d", "hola") == "" and dice("d", "retoma el spec") == ""
    ordena("d", "Bash", command='python3 "/k/scripts/sesion.py" retomar')
    assert pregunta("d") == "" and elige("d") == "" and "última respuesta" in termina("d"), "pedir que retome no es una respuesta"
    ordena("d", "Read", file_path="session.md")
    assert dice("f", "arregla el CSS") == "" and dice("f", "/retomar") == "", "lo dicho antes de empezar tampoco"
    assert dice("g", "sigue con el spec") == "" and pasa("g", "PostToolUse", "Skill", tool_input={"skill": "specfounder:sf-resume"}) == ""
    assert pregunta("g") == "" and elige("g") == "" and "no está en disco" in pregunta("g"), "cargar la skill también es empezar"
    for i in range(MAX_VIGILADAS + 2):
        dice(f"otra{i}", "hola")
    assert list(json.loads((memoria / ".tablero.json").read_text(encoding="utf-8"))["guardado"]) == [f"otra{i + 2}" for i in range(MAX_VIGILADAS)]

    # Con lo común emitido, manda la sesión del módulo; emitida también, ya no hay nada que vigilar
    guarda("session.md", fase="emitido")
    assert dice("e", "/retomar caja") == "" and dice("e", "sí") == "" and dice("e", "no") == ""
    guarda("session.md", "journal.md", en=modulo)
    assert dice("e", "/retomar caja") == "" and dice("e", "sí") == ""
    guarda("journal.md", en=modulo)
    assert "journal.md ha crecido" in pregunta("e")
    guarda("session.md", en=modulo, fase="emitido")
    assert dice("e", "vale") == "" and elige("e") == "" and termina("e") == ""

    assert json.loads(salida_hook("PreToolUse", freno))["hookSpecificOutput"] == {
        "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": freno}
    assert json.loads(salida_hook("Stop", "x"))["hookSpecificOutput"] == {"hookEventName": "Stop", "additionalContext": "x"}
    assert (Path(__file__).parent / "sesion.py").is_file() and "sesion.py" in orden_sesion({}) and orden_sesion({}) in freno
    os.environ["CLAUDE_PROJECT_DIR"] = str(Path(__file__).resolve().parent.parent)
    assert orden_sesion({}) == "python3 scripts/sesion.py", "dentro del proyecto, la ruta es relativa, como en las skills"


def self_test() -> int:
    import io
    import tempfile

    viejo_dir = os.environ.get("CLAUDE_PROJECT_DIR")
    viejo_stdin = sys.stdin
    with tempfile.TemporaryDirectory() as d:
        os.environ["CLAUDE_PROJECT_DIR"] = d
        try:
            procesar_hook({"hook_event_name": "UserPromptSubmit", "prompt": "otra cosa", "cwd": d})
            assert not (Path(d) / ".specfounder").exists(), "el hook no crea nada donde no hay sesión"
            (Path(d) / ".specfounder").mkdir()
            consultas = [{"question": "¿Dominio código o creativo?"}]
            procesar_hook({"hook_event_name": "UserPromptSubmit", "prompt": "especifica un sistema de gastos", "cwd": d})
            procesar_hook({"hook_event_name": "PreToolUse", "tool_name": "Task",
                           "tool_input": {"subagent_type": "general-purpose", "description": "explora el repo"}, "cwd": d})
            # El mismo evento dos veces (hooks del proyecto + repetidos) se cuenta una sola vez.
            for _ in range(2):
                procesar_hook({"hook_event_name": "PreToolUse", "tool_name": "AskUserQuestion",
                               "tool_input": {"questions": consultas}, "cwd": d})
            _, f_estado, f_md = rutas()
            e = json.loads(f_estado.read_text(encoding="utf-8"))
            assert e["estado"] == "esperando tu respuesta", e
            assert e["agentes"][0]["tipo"] == "general-purpose", e
            assert len(e["consultas"]) == 1 and "gastos" in e["solicitud"], e
            procesar_hook({"hook_event_name": "PostToolUse", "tool_name": "AskUserQuestion",
                           "tool_input": {}, "tool_response": {"answers": {"Dominio": "Código"}}, "cwd": d})
            e = json.loads(f_estado.read_text(encoding="utf-8"))
            assert e["consultas"][0]["respuesta"] == "Código", e
            sub = Path(d) / "sub.jsonl"
            sub.write_text(json.dumps({"type": "assistant", "message": {
                "id": "m1", "usage": {"input_tokens": 100, "cache_read_input_tokens": 900, "output_tokens": 10}}}), encoding="utf-8")
            procesar_hook({"hook_event_name": "SubagentStop", "agent_type": "general-purpose",
                           "agent_transcript_path": str(sub), "cwd": d})
            e = json.loads(f_estado.read_text(encoding="utf-8"))
            assert e["agentes"][0]["estado"] == "hecho" and "1 turnos" in e["agentes"][0]["costo"], e
            # control del contexto: aviso una vez, corte en cada respuesta, y releer el disco tras compactar
            hilo = Path(d) / "hilo.jsonl"

            def turno(tokens, ev="UserPromptSubmit", **mas):
                with hilo.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"type": "assistant", "message": {"usage": {"input_tokens": tokens}}}) + "\n")
                turno.n += 1
                return procesar_hook({"hook_event_name": ev, "transcript_path": str(hilo), "cwd": d, "prompt_id": turno.n, **mas})
            turno.n = 0
            viejo_umbral = os.environ.pop("SPECFOUNDER_UMBRAL_CONTEXTO", None)
            assert corte({}) == 130_000 and corte({"ventana": 1_000_000}) == 150_000
            assert turno(140_000) == "", "sin sesión guardada no se avisa"
            (Path(d) / ".specfounder" / "session.md").write_text("x", encoding="utf-8")
            assert turno(60_000) == "" and "No cortes todavía" in turno(100_000) and turno(101_000) == ""
            avisos = aviso_contexto({"contexto": 100_000}, "Stop"), aviso_contexto({"contexto": 140_000}, "UserPromptSubmit")
            assert "sesión del cierre" in avisos[0] and "solo faltan scripts" in avisos[1], avisos
            assert turno(140_000, "PostToolUse", tool_name="Write", agent_id="x") == "", "el contexto de un sub-agente no cuenta"
            assert "paso en curso" in turno(140_000, "PostToolUse", tool_name="Write") and turno(141_000, "PostToolUse", tool_name="Write") == ""
            assert "corta en este turno" in turno(142_000) and "corta en este turno" in turno(143_000)
            assert "⚠ 143k" in f_md.read_text(encoding="utf-8")
            assert turno(143_000, "Stop", context_window={"context_window_size": 1_000_000}) == "" and turno(143_500) == ""
            with hilo.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"type": "system", "subtype": "compact_boundary"}) + "\n")
            assert contexto_actual(str(hilo)) == 0
            assert "relee de disco" in procesar_hook({"hook_event_name": "SessionStart", "source": "compact", "cwd": d})
            assert "No cortes todavía" in turno(120_000), "tras compactar se vuelve a avisar"
            assert salida_hook("PreCompact", procesar_hook({"hook_event_name": "PreCompact", "cwd": d})).startswith("Si la sesión")
            assert json.loads(salida_hook("UserPromptSubmit", "x"))["hookSpecificOutput"]["additionalContext"] == "x"
            probar_aviso_guardado(Path(d) / "guardado")
            os.environ["CLAUDE_PROJECT_DIR"] = d
            os.environ["SPECFOUNDER_UMBRAL_CONTEXTO"] = "90000"
            assert corte({"ventana": 1_000_000}) == 90_000
            os.environ.pop("SPECFOUNDER_UMBRAL_CONTEXTO")
            if viejo_umbral is not None:
                os.environ["SPECFOUNDER_UMBRAL_CONTEXTO"] = viejo_umbral
            for argv in (["tablero.py", "nota", "recordar X"], ["tablero.py", "pendiente", "cerrar rama"],
                         ["tablero.py", "hecho", "1"], ["tablero.py", "fase", "entrevista"],
                         ["tablero.py", "resumen", "avance: dominio elegido"]):
                assert main(argv) == 0, argv
            md = f_md.read_text(encoding="utf-8")
            for esperado in ("# Tablero —", "recordar X", "entrevista", "avance: dominio elegido"):
                assert esperado in md, (esperado, md[:400])
            assert main(["tablero.py", "limpiar"]) == 0
            sys.stdin = io.StringIO("esto no es json")  # un hook malformado nunca rompe la sesión
            assert main(["tablero.py", "hook"]) == 0
        finally:
            sys.stdin = viejo_stdin
            if viejo_dir is None:
                os.environ.pop("CLAUDE_PROJECT_DIR", None)
            else:
                os.environ["CLAUDE_PROJECT_DIR"] = viejo_dir
    print("✓ self-test OK")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if len(argv) < 2:
        print(__doc__)
        return 0
    cmd, args = argv[1], argv[2:]
    if cmd == "hook":
        try:
            payload = json.load(sys.stdin)
            texto = salida_hook(payload.get("hook_event_name", ""), procesar_hook(payload))
            if texto:
                print(texto)
        except Exception:  # un fallo del tablero nunca debe frenar la sesión
            pass
        return 0
    if cmd == "ver":
        try:
            cmd_ver("--seguir" in args)
        except KeyboardInterrupt:
            pass
        return 0
    if cmd == "datos":
        cmd_datos()
        return 0
    texto = " ".join(args).strip()
    if cmd in ("nota", "pendiente", "fase", "resumen", "hecho") and not texto:
        print(f"Falta el argumento de '{cmd}'.", file=sys.stderr)
        return 2
    if cmd == "nota":
        def fn(e):
            e["notas"].append({"ts": ahora(), "texto": corto(texto, 300)})
            del e["notas"][:-MAX_NOTAS]
        mutar(fn)
        print("nota guardada")
    elif cmd == "pendiente":
        def fn(e):
            e["seq"] += 1
            e["pendientes"].append({"n": e["seq"], "texto": corto(texto, 300), "hecho": False, "ts": ahora()})
            return e["seq"]
        print(f"pendiente P{mutar(fn)} guardado")
    elif cmd == "hecho":
        try:
            n = int(texto.lstrip("Pp"))
        except ValueError:
            print("Indica el número del pendiente, p. ej. `hecho 3`.", file=sys.stderr)
            return 2

        def fn(e):
            for p in e["pendientes"]:
                if p["n"] == n:
                    p["hecho"] = True
                    return True
            return False
        if not mutar(fn):
            print(f"No existe el pendiente P{n}.", file=sys.stderr)
            return 1
        print(f"P{n} resuelto")
    elif cmd == "fase":
        def fn(e):
            e["fase"] = corto(texto, 120)
            evento(e, f"fase: {e['fase']}")
        mutar(fn)
        print("fase actualizada")
    elif cmd == "resumen":
        mutar(lambda e: e.update(resumen={"ts": ahora(), "texto": texto[:1200]}))
        print("resumen guardado")
    elif cmd == "limpiar":
        def fn(e):
            e["pendientes"] = [p for p in e["pendientes"] if not p["hecho"]]
            e["consultas"] = [c for c in e["consultas"] if not c.get("respuesta")]
            e["agentes"] = [a for a in e["agentes"] if a["estado"] == "en_curso"]
            e["plan"] = [p for p in e["plan"] if p["estado"] != "hecho"]
            e["eventos"], e["archivos"], e["resumen"] = [], [], None
        mutar(fn)
        print("tablero limpiado")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
