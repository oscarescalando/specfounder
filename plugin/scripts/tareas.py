#!/usr/bin/env python3
"""tareas.py — cola de tareas y textos de issue/commit/PR a partir de TASKS.md, sin modelo.

Uso:
  tareas.py lista [RUTA]                 tabla de tareas con estado, fase y dependencias
  tareas.py siguiente [TG-n] [RUTA]      paquete de la tarea: traza + el fragmento del SPEC que cubre
  tareas.py lote [RUTA]                  tareas de la fase en curso que pueden ir en paralelo ya
  tareas.py hecha TG-n [RUTA]            marca la tarea como hecha (edición mínima: [ ] → [x])
  tareas.py validar [RUTA]               forma del TASKS.md: nada sin leer, ids, traza, prueba, dependencias, fases
  tareas.py issue TG-n [RUTA]            texto del issue (plantilla issue.template.md)
  tareas.py commit TG-n [RUTA] [--tipo fix]   mensaje de commit (plantilla commit.template.md)
  tareas.py pr [N] [RUTA]                texto del PR/merge de la fase N (por defecto, la última con tareas hechas)
  tareas.py --self-test

RUTA es el proyecto o la carpeta de un módulo (.specfounder/modulos/<slug>); por defecto, la actual.
El orden de los argumentos no importa.

Formato de línea (sf-plan), con `depende` y `archivos` opcionales:
  `- [ ] TG-2 · texto · cubre S3.Módulo-X · prueba: SC-1 · depende: TG-1 · archivos: src/x.py, src/y.py`
Fases: `## Fase 1 — nombre (P1)`.
Valen las variantes que en Markdown son lo mismo: viñeta `-`, `*`, `+` o `1.`, con sangrado, `[x]` o `[X]`. Lo que parece
una tarea y no se puede leer (`TG-2: …`, una casilla sin TG-n) es FAIL en `validar` y un aviso en las demás órdenes.
`prueba` admite varios ids: SC-n (criterio del SPEC), CR-n (control de RIESGOS.md) y CO-n (control de
OBSERVABILIDAD.md). Los dos últimos solo existen si el proyecto aplicó esos bloques opcionales.

Las plantillas se leen de persistence/templates/; un proyecto puede sustituir cualquiera
poniendo la suya en .specfounder/plantillas/ con el mismo nombre.

Exit 0 bien · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

FORMATO = "- [ ] TG-n · tarea · cubre S3.X · prueba: SC-n"
LINEA = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[([ xX])\]\s+(TG-\d+)\s+·\s+(.+?)\s*$")
FASE = re.compile(r"^##\s+Fase\b")
# Lo que parece una casilla, una tarea o una fase aunque no tenga la forma exacta: si no se lee, hay que decirlo.
CASILLA = re.compile(r"^[\s>]*(?:(?:[-*+]|\d+[.)])\s*)?\[\s*(?:[xvo]|[^\w\s\]]{1,2})?\s*\](?![(\[:])", re.IGNORECASE)
CASI_TAREA = re.compile(r"^[\s>]*(?P<marca>#{1,6}|\||[-*+]|\d+[.)])?\s*(?:\[[^\]]{0,3}\]\s*)?[*_`~]*(?P<id>TG-\d+)\b")
CASI_FASE = re.compile(r"^\s*(?:#{1,6}|\*\*)\s*fase\s+\d", re.IGNORECASE)
CAMPOS = {"cubre": re.compile(r"^cubre:?\s+(.+)$"), "prueba": re.compile(r"^prueba:\s*(.+)$"),
          "depende": re.compile(r"^depende(?:\s+de)?:\s*(.+)$"), "archivos": re.compile(r"^archivos:\s*(.+)$")}
COMANDOS = ("lista", "siguiente", "lote", "hecha", "validar", "issue", "commit", "pr")
TIPOS = ("feat", "fix", "refactor", "perf", "test", "docs", "security", "chore")
CONTROLES = {"CR": "RIESGOS.md", "CO": "OBSERVABILIDAD.md"}  # bloques opcionales, tras emitir el spec
ID_PRUEBA = re.compile(r"\b(?:SC|CR|CO)-\d+\b")
MAX_LOTE, MAX_ASUNTO, MAX_FRAGMENTO = 3, 72, 6000
POR_BLOQUES = (3, 4)  # módulos y flujos: «S3» a secas no dice cuál; las demás secciones se pueden citar enteras


# ---------- localizar archivos ----------

def buscar_tasks(ruta: Path) -> Path | None:
    candidatos = [ruta / "TASKS.md", ruta / "docs" / "TASKS.md", ruta / ".specfounder" / "TASKS.md"]
    return next((c for c in candidatos if c.is_file()), None)


def buscar_spec(ruta: Path) -> Path | None:
    """El borrador manda sobre el emitido; una carpeta de módulo lleva su SPEC.draft.md dentro."""
    candidatos = [ruta / "SPEC.draft.md", ruta / ".specfounder" / "SPEC.draft.md", ruta / "SPEC.md"]
    return next((c for c in candidatos if c.is_file()), None)


def buscar_control(ruta: Path, sigla: str) -> Path | None:
    nombre = CONTROLES[sigla]
    candidatos = [ruta / ".specfounder" / nombre, ruta / nombre, ruta / "docs" / nombre]
    return next((c for c in candidatos if c.is_file()), None)


def controles(texto: str, sigla: str) -> list[str]:
    """Ids declarados como `- **CR-1:** …`, en orden y con repetidos. Lo comentado no cuenta."""
    limpio = re.sub(r"<!--.*?-->", "", texto, flags=re.DOTALL)
    return re.findall(rf"^\s*[-*]\s+\*\*({sigla}-\d+)\b", limpio, flags=re.MULTILINE)


def leer_controles(ruta: Path) -> str:
    archivos = [f for f in (buscar_control(ruta, sigla) for sigla in CONTROLES) if f]
    return "\n".join(f.read_text(encoding="utf-8") for f in archivos)


def ruta_plantilla(nombre: str, ruta: Path) -> Path:
    aqui = Path(__file__).resolve().parent
    raices = [p for p in (ruta, *ruta.parents) if (p / ".specfounder").is_dir()][:1]
    candidatos = [p / ".specfounder" / "plantillas" / nombre for p in raices] + [
        base / "persistence" / "templates" / nombre
        for base in (aqui.parent / "specfounder-v2",          # repo de SpecFounder
                     aqui.parent,                             # .claude/specfounder/scripts
                     aqui.parent / "specfounder",             # plugin/scripts
                     aqui.parent.parent / "specfounder-v2")]  # .specfounder/scripts (otros IDEs)
    f = next((c for c in candidatos if c.is_file()), None)
    if not f:
        raise FileNotFoundError(f"no encontré la plantilla {nombre}")
    return f


def plantilla(nombre: str, ruta: Path) -> str:
    texto = ruta_plantilla(nombre, ruta).read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->\n?", "", texto, flags=re.DOTALL).strip() + "\n"


def rellenar(texto: str, datos: dict[str, str]) -> str:
    return re.sub(r"\{\{(\w+)\}\}", lambda m: datos.get(m.group(1), m.group(0)), texto)


# ---------- TASKS.md ----------

def separar(valor: str) -> list[str]:
    return [x.strip().strip("`") for x in valor.split(",") if x.strip()]


def visibles(texto: str) -> list[tuple[int, str]]:
    """(número, línea) sin lo comentado ni los bloques de código, que son ejemplos.

    Como en Markdown, un comentario o un bloque de varias líneas empieza al principio de la suya: un `<!--` o unas
    comillas de código dentro de una tarea no tapan las siguientes."""
    ejemplos = r"<!--[^\n]*?-->|^[ \t]*<!--.*?-->|^[ \t]*(`{3,}(?=[^`\n]*$)|~{3,}).*?^[ \t]*\1[`~]*[ \t]*$"
    limpio = re.sub(ejemplos, lambda m: "\n" * m.group(0).count("\n"), texto, flags=re.DOTALL | re.MULTILINE)
    return list(enumerate(limpio.split("\n"), 1))


def tareas(texto: str) -> list[dict]:
    """[{id, hecha, texto, titulo, cubre, prueba, depende, archivos, fase, linea}] en orden."""
    salida, fase = [], "(sin fase)"
    for n, ln in visibles(texto):
        if FASE.match(ln):
            fase = ln.lstrip("# ").strip()
            continue
        m = LINEA.match(ln)
        if not m:
            continue
        t = {"id": m.group(2), "hecha": m.group(1) != " ", "texto": m.group(3), "fase": fase, "linea": n,
             "cubre": "", "prueba": "", "depende": [], "archivos": []}
        titulo = []
        for parte in re.split(r"\s+·\s+", m.group(3)):
            clave = next((c for c, patron in CAMPOS.items() if patron.match(parte)), None)
            if clave is None:
                titulo.append(parte)
                continue
            valor = CAMPOS[clave].match(parte).group(1).strip()
            t[clave] = separar(valor) if clave in ("depende", "archivos") else valor
        t["titulo"] = " · ".join(titulo).strip()
        salida.append(t)
    return salida


def sin_leer(texto: str) -> list[tuple[int, str]]:
    """(línea, texto) de lo que parece una tarea y tiene otra forma. `tareas()` no lo ve: sin aviso, nadie lo haría."""
    leidas, salida = {t["id"] for t in tareas(texto)}, []
    for n, ln in visibles(texto):
        if LINEA.match(ln):
            continue
        m = CASI_TAREA.match(ln)  # sin casilla: un título, una fila de tabla o una línea con los campos de una tarea
        suelta = m and m["id"] not in leidas and ((m["marca"] or "-")[0] in "#|" or re.search(r"\s·\s|\bcubre\b|\bprueba:", ln))
        if CASILLA.match(ln) or suelta:
            salida.append((n, ln.strip()))
    return salida


def fases_sin_leer(texto: str) -> list[tuple[int, str]]:
    """Títulos como `### Fase 2` o `## FASE 2`: sus tareas pasarían a la fase anterior."""
    return [(n, ln.strip()) for n, ln in visibles(texto) if CASI_FASE.match(ln) and not FASE.match(ln)]


def citar(lineas: list[tuple[int, str]]) -> str:
    """Las cuatro primeras, para corregirlas sin abrir el archivo."""
    cortas = [f"línea {n}: «{t if len(t) <= 70 else t[:69] + '…'}»" for n, t in lineas[:4]]
    return ", ".join(cortas) + (f" y {len(lineas) - 4} más" if len(lineas) > 4 else "") or "ninguna"


def ciclo(aristas: dict[str, list[str]]) -> list[str]:
    """Primer ciclo encontrado, como camino [a, b, a]; vacío si no hay."""
    estado: dict[str, int] = {}

    def visitar(n: str, camino: list[str]) -> list[str]:
        estado[n] = 1
        for m in aristas.get(n, []):
            if m not in aristas:
                continue
            if estado.get(m) == 1:
                return camino[camino.index(m):] + [m]
            if not estado.get(m):
                hallado = visitar(m, camino + [m])
                if hallado:
                    return hallado
        estado[n] = 2
        return []

    for nodo in aristas:
        if not estado.get(nodo):
            hallado = visitar(nodo, [nodo])
            if hallado:
                return hallado
    return []


def validar_forma(texto: str) -> list[tuple[bool, str]]:
    ts = tareas(texto)
    ids = [t["id"] for t in ts]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    sin_traza = [t["id"] for t in ts if not t["cubre"]]
    sin_prueba = [t["id"] for t in ts if not t["prueba"]]
    perdidas = [f"{t['id']}→{d}" for t in ts for d in t["depende"] if d not in ids]
    vuelta = ciclo({t["id"]: t["depende"] for t in ts})
    fases = sum(bool(FASE.match(ln)) for _, ln in visibles(texto))
    ilegibles, fases_mal = sin_leer(texto), fases_sin_leer(texto)
    return [
        (not ilegibles, f"toda tarea se lee (sin leer: {citar(ilegibles)}). Forma: «{FORMATO}»"),
        (bool(ts), f"hay tareas TG-n (encontradas {len(ts)})"),
        (not dup, f"ids TG-n únicos (duplicados: {', '.join(dup) or 'ninguno'})"),
        (not sin_traza, f"toda tarea declara «· cubre …» (sin trazabilidad: {', '.join(sin_traza[:4]) or 'ninguna'})"),
        (not sin_prueba, f"toda tarea declara «· prueba: SC-n, CR-n o CO-n» (sin prueba: {', '.join(sin_prueba[:4]) or 'ninguna'})"),
        (not perdidas, f"toda dependencia existe (perdidas: {', '.join(perdidas[:4]) or 'ninguna'})"),
        (not vuelta, f"sin dependencias circulares (ciclo: {' → '.join(vuelta) or 'ninguno'})"),
        (fases >= 1 and not fases_mal, f"hay fases «## Fase n — nombre» (encontradas {fases}; mal escritas: {citar(fases_mal)})"),
    ]


# ---------- traza TASKS → SPEC ----------

def normal(texto: str) -> str:
    """Minúsculas, sin acentos ni signos: «Módulo: Gastos» y «Módulo-Gastos» son lo mismo."""
    plano = "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", plano).strip()


def nombre_corto(texto: str) -> str:
    n = normal(texto)
    corto = re.sub(r"^(modulo|flujo|caso de uso)\s+", "", n)
    return corto or n


def seccion(spec: str, numero: int) -> str:
    """La sección `## N.` con su encabezado."""
    m = re.search(rf"^## {numero}\.?\s.*?(?=^## \d|\Z)", spec, flags=re.MULTILINE | re.DOTALL)
    return m.group(0).strip() if m else ""


def destinos(cubre: str) -> list[tuple[int, str]]:
    """[(sección, apartado)]; el apartado va vacío si se cita la sección entera: `S5`."""
    return [(int(n), nombre.strip()) for n, nombre in re.findall(r"\bS(\d+)(?:\.([^,]+))?", cubre)]


def fragmento(spec: str, numero: int, nombre: str) -> str:
    """El bloque del SPEC que cubre `S<numero>.<nombre>`; vacío si no existe. Sin nombre, la sección entera (salvo POR_BLOQUES)."""
    s, buscado = seccion(spec, numero), nombre_corto(nombre)
    bloques = re.split(r"(?=^### )", s, flags=re.MULTILINE)
    if not s or not buscado:
        return "" if numero in POR_BLOQUES and len(bloques) > 1 else s if len(s) <= MAX_FRAGMENTO else s[:MAX_FRAGMENTO].rsplit("\n", 1)[0]
    titulos = [(nombre_corto(re.sub(r"[—–].*$", "", b.splitlines()[0].lstrip("# "))), b) for b in bloques[1:]]
    for casa in (lambda t: t == buscado, lambda t: t.startswith(buscado), lambda t: buscado in t):
        hallado = next((b for t, b in titulos if casa(t)), None)
        if hallado:
            return hallado.strip()
    # El título de la sección («S4.Flujos de usuario») no dice qué flujo: sería citarla entera
    donde = s.split("\n", 1)[-1] if numero in POR_BLOQUES and len(bloques) > 1 else s
    if buscado in normal(donde):
        return s if len(s) <= MAX_FRAGMENTO else "\n".join(ln for ln in s.splitlines() if buscado in normal(ln))
    return ""


def fragmentos(spec: str, cubre: str) -> str:
    return "\n\n".join(f for f in (fragmento(spec, n, x) for n, x in destinos(cubre)) if f)


def criterio(textos: str, prueba: str) -> str:
    """Lo que exige cada id de la prueba; con más de uno, cada texto lleva delante su id."""
    hallados = []
    for ident in dict.fromkeys(ID_PRUEBA.findall(prueba)):
        m = re.search(rf"\*\*{ident}\b[^*]*\*\*:?\s*(.+)", textos)
        if m:
            hallados.append((ident, re.sub(r"\s+·\s+evidencia:.*$", "", m.group(1).strip())))
    return hallados[0][1] if len(hallados) == 1 else " · ".join(f"{i}: {x}" for i, x in hallados)


# ---------- salidas ----------

def lista_para(ts: list[dict], t: dict) -> bool:
    hechas = {x["id"] for x in ts if x["hecha"]}
    return not t["hecha"] and all(d in hechas for d in t["depende"])


def elegir(ts: list[dict], ident: str | None) -> tuple[dict | None, str]:
    if ident:
        t = next((t for t in ts if t["id"] == ident), None)
        return t, "" if t else f"no existe {ident} en TASKS.md"
    if not ts:
        return None, "TASKS.md no tiene ninguna tarea"
    if all(t["hecha"] for t in ts):
        return None, "no hay tareas pendientes — TASKS.md completo"
    t = next((t for t in ts if lista_para(ts, t)), None)
    return t, "" if t else "todas las tareas pendientes esperan a otra sin terminar: revisa `depende`"


def paquete(ts: list[dict], ident: str | None, spec: str = "", extra: str = "") -> str:
    t, aviso = elegir(ts, ident)
    if not t:
        return aviso
    s = [f"PAQUETE {t['id']} · {t['fase']}", f"- Tarea: {t['titulo']}", f"- Trazabilidad: cubre {t['cubre'] or 'NO DECLARADA'}"]
    if t["prueba"]:
        exige = criterio(f"{spec}\n{extra}", t["prueba"])
        s.append(f"- Prueba esperada: {t['prueba']}" + (f" — {exige}" if exige else ""))
    if t["depende"]:
        s.append(f"- Depende de: {', '.join(t['depende'])}")
    if t["archivos"]:
        s.append(f"- Archivos previstos: {', '.join(t['archivos'])}")
    s.append(f"- Pendientes en TASKS.md: {sum(1 for x in ts if not x['hecha'])} de {len(ts)}")
    trozo = fragmentos(spec, t["cubre"])
    if trozo:
        s += ["- Fragmento del SPEC (no hace falta abrir el archivo):", "", trozo]
    else:
        s.append("- Lee del SPEC la sección citada antes de escribir código.")
    return "\n".join(s)


def lote(ts: list[dict]) -> list[dict]:
    """Tareas de la fase en curso lanzables a la vez: sin dependencias vivas ni archivos en común.

    Sin `archivos` declarados no hay forma de saber si chocan: esa tarea va sola.
    """
    fase = next((t["fase"] for t in ts if not t["hecha"]), None)
    elegidas: list[dict] = []
    for t in (t for t in ts if t["fase"] == fase and lista_para(ts, t)):
        if not t["archivos"]:
            if not elegidas:
                return [t]
            continue
        ocupados = [a for e in elegidas for a in e["archivos"]]
        choca = any(a == b or a.startswith(b.rstrip("/") + "/") or b.startswith(a.rstrip("/") + "/")
                    for a in t["archivos"] for b in ocupados)
        if not choca:
            elegidas.append(t)
        if len(elegidas) == MAX_LOTE:
            break
    return elegidas


def alcance(cubre: str) -> str:
    d = destinos(cubre)
    return nombre_corto(d[0][1]).replace(" ", "-") if d else ""


def asunto(tipo: str, ambito: str, descripcion: str) -> str:
    descripcion = descripcion.strip().rstrip(".")
    # La barrera de commits exige minúscula inicial; una sigla se baja entera («mvp», no «mVP»).
    n = len(descripcion.split(" ", 1)[0]) if descripcion[1:2].isupper() else 1
    descripcion = descripcion[:n].lower() + descripcion[n:]
    cabeza = f"{tipo}({ambito}): " if ambito else f"{tipo}: "
    if len(cabeza + descripcion) <= MAX_ASUNTO:
        return cabeza + descripcion
    return cabeza + descripcion[:MAX_ASUNTO - len(cabeza) - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def datos_tarea(t: dict, spec: str, tipo: str = "feat", extra: str = "") -> dict[str, str]:
    return {"id": t["id"], "titulo": t["titulo"], "fase": t["fase"], "cubre": t["cubre"] or "—", "prueba": t["prueba"] or "—",
            "criterio": criterio(f"{spec}\n{extra}", t["prueba"]) or "ver el SPEC", "depende": ", ".join(t["depende"]) or "ninguna",
            "archivos": ", ".join(t["archivos"]) or "por determinar",
            "fragmento": fragmentos(spec, t["cubre"]) or f"Ver {t['cubre'] or 'el SPEC'}.",
            "asunto": asunto(tipo, alcance(t["cubre"]), t["titulo"])}


def texto_pr(ts: list[dict], numero: str | None, spec: str, modelo: str) -> tuple[str, str]:
    fases = list(dict.fromkeys(t["fase"] for t in ts))
    if numero:
        fase = next((f for f in fases if re.match(rf"Fase\s+{numero}\b", f)), None)
        if not fase:
            return "", f"no existe la fase {numero} en TASKS.md"
    else:
        fase = next((f for f in reversed(fases) if any(t["hecha"] for t in ts if t["fase"] == f)), None)
        if not fase:
            return "", "todavía no hay tareas hechas"
    hechas = [t for t in ts if t["fase"] == fase and t["hecha"]]
    faltan = [t for t in ts if t["fase"] == fase and not t["hecha"]]
    if not hechas:
        return "", f"{fase}: no hay tareas hechas"
    corto = re.sub(r"\s*\(P\d\)\s*$", "", re.sub(r"^Fase\s+\S+\s*[—–-]*\s*", "", fase)) or fase
    num = re.search(r"\d+", fase)
    datos = {"titulo": asunto("feat", f"fase-{num.group(0)}" if num else "", corto), "fase": fase,
             "tareas": "\n".join(f"- {t['id']} · {t['titulo']}" for t in hechas),
             "traza": "\n".join(f"| {t['id']} | {t['cubre']} | {t['prueba'] or '—'} |" for t in hechas),
             "pendientes": "\n".join(f"- {t['id']} · {t['titulo']}" for t in faltan) or "Nada: la fase queda completa."}
    return rellenar(modelo, datos), ""


def marcar(texto: str, f: Path, ident: str) -> int:
    t = next((t for t in tareas(texto) if t["id"] == ident and not t["hecha"]), None)
    if not t:
        print(f"✗ no hay tarea pendiente {ident}", file=sys.stderr)
        return 1
    lineas = texto.split("\n")
    lineas[t["linea"] - 1] = lineas[t["linea"] - 1].replace("[ ]", "[x]", 1)
    f.write_text("\n".join(lineas), encoding="utf-8")
    print(f"{ident} marcada como hecha")
    return 0


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    texto = """# TASKS — demo

## Fase 1 — MVP (P1)

- [ ] TG-1 · Registrar gasto con monto y fecha · cubre S3.Módulo-Gastos · prueba: SC-1 · archivos: src/gastos
- [ ] TG-2 · calcular saldo del grupo · cubre S3.Módulo-Saldo · prueba: SC-2 · archivos: src/saldo.py
- [x] TG-3 · login de usuario · cubre S2.Usuarios · prueba: SC-1
- [ ] TG-5 · editar gasto · cubre S4.Flujo-Registrar gasto · prueba: SC-1 · archivos: src/gastos/editar.py
- [ ] TG-6 · cerrar cuentas · cubre S3.Módulo-Saldo · prueba: SC-2 · depende: TG-2 · archivos: src/cierre.py

## Fase 2 — Extras (P2)

- [ ] TG-4 · exportar a CSV · cubre S3.Módulo-Reportes · prueba: SC-1
"""
    spec = """# SPEC

## 1. Visión
- **SC-1:** registrar un gasto toma < 30s
- **SC-2:** el saldo es exacto

## 2. Usuarios y Casos de Uso
- **Miembro:** registra

## 3. Funcionalidades por Módulo
### Módulo: Gastos — Prioridad: P1
- El usuario puede registrar un gasto

### Módulo: Saldo — Prioridad: P1
- El sistema calcula el saldo

## 4. Flujos de Usuario
### Flujo: Registrar gasto
1. Abre el grupo
"""
    ts = tareas(texto)
    assert len(ts) == 6 and ts[0]["id"] == "TG-1" and ts[2]["hecha"], ts
    assert ts[0]["cubre"] == "S3.Módulo-Gastos" and ts[0]["prueba"] == "SC-1" and ts[0]["archivos"] == ["src/gastos"], ts[0]
    assert ts[4]["depende"] == ["TG-2"] and "Fase 2" in ts[5]["fase"], ts
    assert not [m for g, m in validar_forma(texto) if not g]
    roto = texto.replace("· cubre S3.Módulo-Saldo · prueba: SC-2 · archivos: src/saldo.py", "· depende: TG-6, TG-99").replace("TG-4", "TG-3")
    fallos = " | ".join(m for g, m in validar_forma(roto) if not g)
    for esperado in ("duplicados: TG-3", "sin trazabilidad: TG-2", "sin prueba: TG-2", "TG-2→TG-99", "ciclo: TG-2 → TG-6 → TG-2"):
        assert esperado in fallos, (esperado, fallos)
    # Lo que en Markdown es lo mismo se lee igual; lo comentado y los bloques de código son ejemplos.
    igual = (texto.replace("- [ ] TG-2", "  * [ ] TG-2").replace("- [x] TG-3", "+ [X] TG-3").replace("- [ ] TG-4", "1. [ ] TG-4")
             + "\n<!-- así:\n- [ ] TG-7 · x\n-->\n```\n- [ ] TG-8: y\n```\n")
    assert [{**t, "linea": 0} for t in tareas(igual)] == [{**t, "linea": 0} for t in ts] and not sin_leer(igual), tareas(igual)
    raro = "- [ ] TG-1 · quitar `<!--` sueltos\n```x```\n- [ ] TG-2 · b <!-- nota -->\n- [ ] TG-3 · y los `-->`\n```\n- [ ] TG-4 · c\n"
    assert [t["titulo"] for t in tareas(raro)] == ["quitar `<!--` sueltos", "b", "y los `-->`", "c"], tareas(raro)
    # Lo que parece una tarea y tiene otra forma no se pierde en silencio: se nombra su línea.
    for mala in ("- [ ] TG-2: calcular saldo · cubre S3.Módulo-Saldo · prueba: SC-2", "- [ ] TG-2 - calcular saldo", "- [ ] TG-2· saldo",
                 "- [ ] **TG-2** · calcular saldo", "- [ ] calcular el saldo", "- [] TG-2 · calcular saldo", "- [x]TG-2 · calcular saldo",
                 "- [✓] TG-2 · calcular saldo", "-[ ] TG-2 · calcular saldo", "- TG-2 · calcular saldo · cubre S3.Módulo-Saldo · prueba: SC-2",
                 "### TG-2 — calcular saldo", "| TG-2 | calcular saldo | S3.Módulo-Saldo |"):
        malo = texto.replace("- [ ] TG-2 · calcular saldo del grupo · cubre S3.Módulo-Saldo · prueba: SC-2 · archivos: src/saldo.py", mala)
        assert malo != texto and sin_leer(malo) == [(6, mala)], (mala, sin_leer(malo))
        assert "línea 6: «" in " | ".join(m for g, m in validar_forma(malo) if not g), mala
    for nota in ("- TG-1 va primero: lo pide el ADR-2", "Notas sobre TG-3 · login", "| TG-1 | hecha |", "- [guía](docs/x.md)", "- [1] Libro"):
        assert not sin_leer(texto + nota + "\n"), nota
    assert "mal escritas: línea 11: «### Fase 2" in " | ".join(m for g, m in validar_forma(texto.replace("## Fase 2", "### Fase 2")) if not g)
    # El nombre del TASKS casa con el encabezado del SPEC aunque cambien acentos, guiones o el prefijo.
    assert fragmento(spec, 3, "Módulo-Gastos").startswith("### Módulo: Gastos") and "Saldo" not in fragmento(spec, 3, "modulo_gastos")
    assert "Abre el grupo" in fragmento(spec, 4, "Flujo-Registrar gasto") and "Miembro" in fragmento(spec, 2, "Usuarios")
    assert fragmento(spec, 3, "Módulo-Nada") == "" and fragmento(spec, 8, "Gastos") == ""
    # El título de la sección tampoco dice qué módulo; lo que se dice dentro de un bloque, sí. Sin bloques, es la sección entera.
    assert fragmento(spec, 3, "Funcionalidades") == "" == fragmento(spec, 4, "Flujos de Usuario") and "### Módulo: Saldo" in fragmento(spec, 3, "calcula el saldo")
    assert "1. Abre" in fragmento(spec.replace("### Flujo: Registrar gasto\n", ""), 4, "Flujos de Usuario") and "Miembro" in fragmento(spec, 2, "Casos de uso")
    # «S5» es la arquitectura entera, con sus apartados; «S3» no dice qué módulo
    assert destinos("S5, S3.Módulo-Gastos, S6") == [(5, ""), (3, "Módulo-Gastos"), (6, "")]
    llana = spec + "\n## 5. Arquitectura\n- **Almacenamiento:** en S3 de la UE\n- **Plataforma:** web\n### Decisiones\n- ninguna\n"
    assert "Almacenamiento" in fragmento(llana, 5, "") and "web" in fragmentos(llana, "S5") and fragmento(llana, 3, "") == "" == fragmento(llana, 9, "")
    largo = fragmento(llana + "- **Nota:** x\n" * 900, 5, "")
    assert 5000 < len(largo) <= MAX_FRAGMENTO and largo.endswith("x"), "se corta por una línea entera"
    paq = paquete(ts, None, spec)
    for esperado in ("PAQUETE TG-1", "registrar un gasto toma < 30s", "### Módulo: Gastos", "Pendientes en TASKS.md: 5 de 6"):
        assert esperado in paq, (esperado, paq)
    assert "no existe TG-9" in paquete(ts, "TG-9")
    # TG-5 toca una carpeta de TG-1 y TG-6 espera a TG-2: ninguna de las dos entra al lote.
    assert [t["id"] for t in lote(ts)] == ["TG-1", "TG-2"], lote(ts)
    assert [t["id"] for t in lote(tareas(texto.replace(" · archivos: src/gastos\n", "\n")))] == ["TG-1"]
    largo = asunto("feat", "gastos", "Registrar " + "un gasto compartido " * 6)
    assert len(largo) <= MAX_ASUNTO and largo.startswith("feat(gastos): registrar")

    def correr(*args: str) -> tuple[int, str]:
        s = io.StringIO()
        with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
            codigo = main(["tareas.py", *args])
        return codigo, s.getvalue()

    # La línea de comandos tal como la documentan las skills (los argumentos en cualquier orden).
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "TASKS.md").write_text(texto, encoding="utf-8")
        (p / ".specfounder").mkdir()
        (p / ".specfounder" / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        assert correr("siguiente", "TG-2", d)[1].startswith("PAQUETE TG-2") and correr("siguiente", d, "TG-2")[0] == 0
        assert correr("siguiente", "TG-9", d)[0] == 1 and correr("hecha", d)[0] == 2 and correr("nada", d)[0] == 2
        assert correr("lista", str(p / "no-existe"))[0] == 1
        assert correr("hecha", "TG-1", d)[0] == 0 and correr("hecha", "TG-1", d)[0] == 1
        assert "- [x] TG-1" in (p / "TASKS.md").read_text(encoding="utf-8")
        cod, issue = correr("issue", "TG-2", d)
        assert cod == 0 and "TG-2" in issue and "el saldo es exacto" in issue and "{{" not in issue, issue
        cod, commit = correr("commit", "TG-1", d, "--tipo", "fix")
        assert cod == 0 and commit.startswith("fix(gastos): registrar gasto con monto y fecha\n") and "{{" not in commit, commit
        assert correr("commit", "TG-1", d, "--tipo", "otro")[0] == 2
        cod, pr = correr("pr", "1", d)
        assert cod == 0 and pr.startswith("feat(fase-1): mvp") and "TG-3" in pr and "TG-6" in pr and "{{" not in pr, pr
        assert correr("pr", "2", d)[0] == 1
        # Con una tarea sin leer se puede seguir, avisando; lo que no se puede es dar el trabajo por terminado.
        hecho = texto.replace("[ ]", "[x]")
        for contenido, ordenes, codigo, dice in (
                (hecho, ("siguiente", "lote"), 0, "TASKS.md completo"), ("# TASKS\n", ("siguiente", "lote"), 1, "ninguna tarea"),
                (hecho + "- [ ] TG-9: borrar\n", ("siguiente", "lote", "pr"), 1, "línea 14: «- [ ] TG-9: borrar»"),
                (texto + "- [ ] TG-9: borrar\n", ("siguiente", "lote", "lista"), 0, "Aviso: en TASKS.md hay tareas que no se leen: línea 14")):
            (p / "TASKS.md").write_text(contenido, encoding="utf-8")
            for orden in ordenes:
                cod, dicho = correr(orden, d)
                assert cod == codigo and dice in dicho and (codigo == 0 or "completo" not in dicho), (orden, cod, dicho)
        # Se marca la tarea, no el ejemplo comentado que lleva su mismo id, y no cambia nada más.
        (p / "TASKS.md").write_text("<!--\n- [ ] TG-1 · ejemplo\n-->\n  * [ ] TG-1 · real [ ]\n", encoding="utf-8")
        assert correr("hecha", "TG-1", d)[0] == 0
        assert (p / "TASKS.md").read_text(encoding="utf-8") == "<!--\n- [ ] TG-1 · ejemplo\n-->\n  * [x] TG-1 · real [ ]\n"
        # Una tarea puede apuntar a un control: el paquete y el issue traen su texto.
        (p / ".specfounder" / "RIESGOS.md").write_text(
            "<!-- - **CR-9:** ejemplo -->\n- **CR-1:** solo el dueño ve sus gastos\n- **CR-1:** repetido\n", encoding="utf-8")
        assert controles(leer_controles(p), "CR") == ["CR-1", "CR-1"]
        (p / "TASKS.md").write_text(texto.replace("Módulo-Saldo · prueba: SC-2 · archivos", "Módulo-Saldo · prueba: SC-2, CR-1 · archivos"),
                                    encoding="utf-8")
        for orden in ("siguiente", "issue"):
            salida = correr(orden, "TG-2", d)[1]
            assert "SC-2: el saldo es exacto · CR-1: solo el dueño ve sus gastos" in salida, salida
        # Plantilla propia del proyecto.
        (p / ".specfounder" / "plantillas").mkdir()
        (p / ".specfounder" / "plantillas" / "commit.template.md").write_text("{{asunto}} [{{id}}]\n", encoding="utf-8")
        assert correr("commit", "TG-1", d)[1].strip().endswith("[TG-1]")
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if not args or args[0] not in COMANDOS:
        print(__doc__)
        return 2
    cmd, resto, tipo = args[0], args[1:], "feat"
    if "--tipo" in resto:
        i = resto.index("--tipo")
        tipo = resto[i + 1] if i + 1 < len(resto) else ""
        resto = resto[:i] + resto[i + 2:]
        if tipo not in TIPOS:
            print(f"✗ --tipo debe ser uno de: {', '.join(TIPOS)}", file=sys.stderr)
            return 2
    ident = next((a for a in resto if re.fullmatch(r"TG-\d+", a)), None)
    numero = next((a for a in resto if a.isdigit()), None) if cmd == "pr" else None
    ruta = Path(next((a for a in resto if a not in (ident, numero)), ".")).expanduser().resolve()
    if cmd in ("hecha", "issue", "commit") and not ident:
        print(f"uso: tareas.py {cmd} TG-n [RUTA]", file=sys.stderr)
        return 2
    f = buscar_tasks(ruta)
    if not f:
        print(f"✗ no encontré TASKS.md en {ruta} (busqué en ./, ./docs/ y ./.specfounder/)", file=sys.stderr)
        return 1
    texto = f.read_text(encoding="utf-8")
    ts, spec_f = tareas(texto), buscar_spec(ruta)
    spec = spec_f.read_text(encoding="utf-8") if spec_f else ""
    extra = leer_controles(ruta)
    if cmd == "validar":
        resultados = validar_forma(texto)
        fallos = [m for ok, m in resultados if not ok]
        for m in fallos:
            print(f"✗ {m}")
        print(f"FAIL: TASKS.md ({len(fallos)} en rojo)" if fallos else f"PASS: TASKS.md ({len(resultados)} comprobaciones)")
        return 1 if fallos else 0
    ilegibles = sin_leer(texto)
    if ilegibles:
        # El PR y «no queda nada» dan el trabajo por terminado: con tareas sin leer no se puede afirmar.
        cierra = cmd == "pr" or (cmd in ("siguiente", "lote") and not ident and all(t["hecha"] for t in ts))
        print(f"{'✗' if cierra else 'Aviso:'} en TASKS.md hay tareas que no se leen: {citar(ilegibles)}. "
              f"Escríbelas como «{FORMATO}» y comprueba con tareas.py validar", file=sys.stderr)
        if cierra:
            return 1
    if cmd == "lista":
        print("| Tarea | Estado | Fase | Cubre | Depende |\n|---|---|---|---|---|")
        for t in ts:
            print(f"| {t['id']} | {'[x]' if t['hecha'] else '[ ]'} | {t['fase']} | {t['cubre'] or '—'} | {', '.join(t['depende']) or '—'} |")
        return 0
    if cmd == "hecha":
        return marcar(texto, f, ident)
    if cmd == "lote":
        elegidas = lote(ts)
        print(f"LOTE: {', '.join(t['id'] for t in elegidas)}" if elegidas else elegir(ts, None)[1])
        return 0 if ts else 1
    if cmd == "siguiente":
        print(paquete(ts, ident, spec, extra))
        return 1 if not ts or ident and not any(t["id"] == ident for t in ts) else 0
    try:
        if cmd == "pr":
            salida, error = texto_pr(ts, numero, spec, plantilla("pr.template.md", ruta))
        else:
            t, error = elegir(ts, ident)
            salida = rellenar(plantilla(f"{cmd}.template.md", ruta), datos_tarea(t, spec, tipo, extra)) if t else ""
    except FileNotFoundError as exc:
        salida, error = "", str(exc)
    if error:
        print(f"✗ {error}", file=sys.stderr)
        return 1
    print(salida, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
