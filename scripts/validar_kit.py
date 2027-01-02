#!/usr/bin/env python3
"""validar_kit.py — consistencia del propio repo SpecFounder (determinista, sin modelo).

Uso:
  validar_kit.py [RAIZ]     por defecto, la raíz del repo
  validar_kit.py --self-test

Comprueba:
  - versión única: bloque VERSION del README = primera entrada del CHANGELOG = RELEASE-NOTES
    = cabecera del coordinator
  - skills (specfounder-v2/skills/): `name` igual a su carpeta, descripción ≤ 300 caracteres,
    SKILL.md ≤ 120 líneas, enlaces existentes y referencias de references/ enlazadas
  - agentes (specfounder-v2/agents/): los 3 sub-agentes batch están instalados por el instalador
    con `model`, `tools`, `maxTurns` y descripción ≤ 350; los sombreros están referenciados
    por el coordinator
  - presupuesto de lo que se carga siempre (descripciones de skills + agentes) ≤ 9,5 KB
  - comandos: iniciar/retomar/ayuda en sus 4 variantes, con el frontmatter primero
  - cargadores: los que mandan leer el monolito piden leerlo entero, dicen dónde acaba y cómo guardar
  - EMPEZAR-AQUI.md: su bloque entre marcadores es idéntico al del monolito canónico
  - paridad coordinator ↔ monolito: los marcadores de reglas inviolables están en ambos
  - topes: ningún .md del kit > 150 KB ni con líneas > 1.500 caracteres
  - scripts y barrera de commits con --self-test en verde (probar_instalacion.py instala el kit en
    proyectos temporales y prueba allí sus hooks) y REFERENCIA.md al día

Exit 0 si todo pasa, 1 si hay fallos.
"""
from __future__ import annotations

import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MAX_DESC_SKILL, MAX_DESC_AGENTE, MAX_LINEAS_SKILL, MAX_SIEMPRE_KB = 300, 350, 120, 9.5
MAX_KB_ARCHIVO, MAX_CHARS_LINEA = 150, 1500
MAX_BYTES_AGENTS = 32 * 1024  # Codex deja de leer AGENTS.md ahí (`project_doc_max_bytes`, valor de fábrica)
ENLACE = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
AGENTES_BATCH = ("sf-explorer", "sf-verifier", "sf-emitter", "sf-analista-riesgos")
AGENTE_CICLO = ("sf-implementador", "sf-evaluador-calidad", "sf-revisor-seguridad",
                "sf-refutador", "sf-depurador", "sf-documentador")
AGENTES_SOMBRERO = ("vision-generator", "interviewer", "glossarist", "architect-adr")
COMANDOS = ("iniciar", "retomar", "ayuda")
HERRAMIENTAS = ("claude-code", "codex", "cursor", "opencode")
# Piezas del kit que las skills referencian con ../ — al emitir skills a destino (instalador o plugin)
# esos enlaces se reapuntan a la copia del kit (../../specfounder/<pieza>). Los ../ a OTRA skill no se tocan.
REAPUNTAR = ("persistence", "domains", "methodologies", "agents", "RENDIMIENTO.md")
# Paridad coordinator ↔ monolito: una regla de comportamiento vive en los dos, con su redacción propia.
PARIDAD = (
    (r"checkpoint.*inviolable", r"CHECKPOINT \(inviolable\)"),
    (r"aprobaciones van siempre solas", r"aprobaciones van siempre solas"),
    (r"corte_por_fase", r"corte_por_fase"),
    (r"IGUALDAD SEMÁNTICA", r"IGUALDAD SEMÁNTICA"),
    (r"máximo 2 párrafos", r"MÁXIMO 2 PÁRRAFOS"),
    (r"archivo:línea", r"archivo:línea"),
    (r"journal", r"journal\.md"),
    (r"<programa>", r"<programa>"),
    (r"8 módulos o más", r"8 módulos o más"),
    (r"nunca el SPEC de otro módulo", r"nunca el SPEC de otro módulo"),
    (r"BLOQUES OPCIONALES \(solo código, siempre después de emitir\)", r"BLOQUES OPCIONALES \(solo código, siempre después de emitir\)"),
    (r"4 Flujos de usuario · 5 Arquitectura · 6 Requisitos no funcionales", r"4 Flujos de usuario · 5 Arquitectura · 6 Requisitos no funcionales"),
    (r"la ronda entera, como la verá el usuario", r"la ronda entera, tal como la verá el usuario"),
    (r"_Evitar_ solo van palabras que alguien ya usó", r"_Evitar_: solo palabras que alguien ya usó"),
    (r"va en la sección a la que pertenece, no al final", r"escríbelo en su sección \(no al final\)"),
    (r"hasta el plan, que no empieza sin decidirlo", r"Lo «a decidir» que toque en la Fase 1 se pregunta antes"),
    (r"solo la parte que no esté ya contestada", r"solo la parte que no esté ya contestada"),
)


# Regla antigua (≤ v2.3) sustituida por las rondas de hasta 4: que no reaparezca en ningún documento.
REGLA_VIEJA = re.compile(r"una (sola )?pregunta (de descubrimiento )?por turno|nunca dos preguntas", re.IGNORECASE)
CITA_SCRIPT = re.compile(r"\.claude/specfounder/scripts/([\w-]+\.py)")


def frontmatter(texto: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", texto, flags=re.DOTALL)
    campos: dict[str, str] = {}
    for linea in (m.group(1).splitlines() if m else []):
        if re.match(r"^[A-Za-z-]+:", linea):
            clave, valor = linea.split(":", 1)
            campos[clave.strip()] = valor.strip().strip("\"'")
    return campos


def emit_agent_del_instalador(instalador: str) -> dict[str, dict[str, str]]:
    """Parsea las llamadas emit_agent de install-claude-code.sh → {nombre: {model, tools, maxTurns, desc}}."""
    out: dict[str, dict[str, str]] = {}
    limpio = instalador.replace("\\\n", " ")  # continuación de línea de shell
    for m in re.finditer(r'emit_agent\s+"([^"]+)"\s+"([^"]*)"\s+"([^"]*)"\s+"([^"]*)"\s+"((?:[^"\\]|\\.)*)"\s+"([^"]+)"', limpio, flags=re.DOTALL):
        nombre, modelo, tools, turnos, desc, fuente = m.groups()
        out[nombre] = {"model": modelo, "tools": tools, "maxTurns": turnos, "desc": desc.replace('\\"', '"'), "src": fuente}
    return out


def anatomia(carpeta: Path, etiqueta: str) -> list[tuple[bool, str]]:
    """Enlaces de SKILL.md existentes y referencias de references/ enlazadas (convención de skills/ANATOMIA.md)."""
    texto = (carpeta / "SKILL.md").read_text(encoding="utf-8")
    r: list[tuple[bool, str]] = []
    rotos = [e for e in ENLACE.findall(texto)
             if not e.startswith(("http", "/", "mailto:")) and not (carpeta / e).exists()]
    r.append((not rotos, f"{etiqueta}: los enlaces de SKILL.md existen (rotos: {', '.join(rotos[:4]) or 'ninguno'})"))
    # Los ../ (simples o dobles) que salen de la skill apuntan a una skill hermana o a una pieza
    # del kit (REAPUNTAR): si apuntan a otra cosa, el instalador/plugin no sabrán reapuntarlos.
    habilidades = {d.name for d in carpeta.parent.iterdir() if d.is_dir()}
    fuera = sorted({e for e in ENLACE.findall(texto) if e.startswith("..")
                    and e.lstrip("./").split("/")[0] not in habilidades | set(REAPUNTAR)})
    r.append((not fuera, f"{etiqueta}: los ../ apuntan a skills hermanas o al kit (fuera: {', '.join(fuera[:3]) or 'ninguno'})"))
    refs = [f for f in (carpeta / "references").rglob("*") if f.is_file()] if (carpeta / "references").is_dir() else []
    sueltas = [f.name for f in refs if f.name not in texto]
    if refs:
        r.append((not sueltas, f"{etiqueta}: toda referencia está enlazada (sin enlazar: {', '.join(sueltas[:4]) or 'ninguna'})"))
    return r


def versiones(raiz: Path) -> tuple[str | None, list[tuple[bool, str]]]:
    def leer(rel: str) -> str:
        f = raiz / rel
        return f.read_text(encoding="utf-8") if f.exists() else ""

    readme = leer("README.md")
    m = re.search(r"<!-- VERSION:START -->.*?`v(\d+\.\d+\.\d+)`", readme, flags=re.DOTALL)
    version = m.group(1) if m else None
    changelog = re.search(r"^## v(\d+\.\d+\.\d+)", leer("CHANGELOG.md"), flags=re.MULTILINE)
    notas = re.search(r"v(\d+\.\d+\.\d+)", leer("RELEASE-NOTES.md"))
    coord = re.search(r"\*\*Versión:\*\*\s*v?(\d+\.\d+\.\d+)", leer("specfounder-v2/core/coordinator.md"))
    r = [
        (bool(version), f"README declara la versión en su bloque VERSION (dice {version or 'nada'})"),
        (bool(changelog) and changelog.group(1) == version,
         f"CHANGELOG abre con la versión {version or '?'} (abre con {changelog.group(1) if changelog else 'nada'})"),
        (bool(notas) and notas.group(1) == version,
         f"RELEASE-NOTES corresponde a la versión {version or '?'} (dice {notas.group(1) if notas else 'nada'})"),
        (bool(coord) and coord.group(1) == version,
         f"coordinator.md declara la versión {version or '?'} (dice {coord.group(1) if coord else 'nada'})"),
    ]
    for rel, patron in ((".claude-plugin/marketplace.json", r'"version":\s*"([^"]+)"'),
                        ("specfounder-v2/persistence/templates/session.template.md", r'spec_founder_version:\s*"([^"]+)"')):
        if (raiz / rel).is_file():
            m = re.search(patron, leer(rel))
            r.append((bool(m) and m.group(1) == version,
                      f"{Path(rel).name} declara la versión {version or '?'} (dice {m.group(1) if m else 'nada'})"))
    return version, r


def distribucion(raiz: Path) -> list[tuple[bool, str]]:
    """Lo que las skills y agentes citan viaja en las tres vías de distribución."""
    def leer(rel: str) -> str:
        f = raiz / rel
        return f.read_text(encoding="utf-8") if f.is_file() else ""

    kit = raiz / "specfounder-v2"
    citados = {s for f in [*kit.glob("skills/*/SKILL.md"), *kit.glob("agents/*.md")]
               for s in CITA_SCRIPT.findall(f.read_text(encoding="utf-8"))}
    r = []
    for via in ("scripts/install-claude-code.sh", "scripts/construir_plugin.py", "scripts/instalar.py"):
        texto = leer(via)
        if texto:
            faltan = sorted(s for s in citados if s not in texto)
            r.append((not faltan, f"{via} distribuye todos los scripts citados (faltan: {', '.join(faltan) or 'ninguno'})"))
    rend = leer("specfounder-v2/RENDIMIENTO.md")
    if rend:
        filas = [ln for ln in rend.splitlines() if ln.startswith("| **")]
        malos = [n for n, a in emit_agent_del_instalador(leer("scripts/install-claude-code.sh")).items()
                 if not any(f"`{a['model']}`" in ln and f"`{n}`" in ln for ln in filas)]
        r.append((not malos, f"RENDIMIENTO.md §6 reparte los agentes como el instalador (difieren: {', '.join(malos) or 'ninguno'})"))
    return r


def bloque_monolito(monolito: str) -> str:
    lineas, dentro = [], False
    for ln in monolito.splitlines():
        if ln.strip() == "```":
            dentro = not dentro
            continue
        if dentro:
            lineas.append(ln)
    return "\n".join(lineas)


def cargadores(raiz: Path, mono: str) -> list[tuple[bool, str]]:
    """Los textos que mandan leer el monolito: es largo, y una lectura cortada se salta las reglas de guardado."""
    textos = {f"specfounder-v2/comandos/{cmd}.{h}.md": None for cmd in ("iniciar", "retomar") for h in HERRAMIENTAS if h != "claude-code"}
    textos.update({"INICIAR.md": None, "scripts/instalar.py": "PUNTERO_AGENTS"})
    final = (re.findall(r"^</[\w-]+>$", bloque_monolito(mono), flags=re.MULTILINE) or ["(sin etiqueta final)"])[-1]
    r = []
    for rel, trozo in textos.items():
        texto = (raiz / rel).read_text(encoding="utf-8") if (raiz / rel).is_file() else ""
        if trozo:  # de un script, solo el texto que copia al proyecto
            texto = (re.search(rf'^{trozo} = """(.*?)"""', texto, flags=re.MULTILINE | re.DOTALL) or ["", ""])[1]
        faltan = [q for q, esta in (("leerlo ENTERO", "ENTERO" in texto), (f"el final `{final}`", f"`{final}`" in texto),
                                    ("`sesion.py guardar`", "sesion.py guardar" in texto)) if not esta]
        r.append((not faltan, f"cargador {Path(rel).name}: pide leer el monolito entero y guardar con el script (falta: {', '.join(faltan) or 'nada'})"))
    return r


def pegado_en_agents(mono: str, guia: str) -> int:
    """Bytes de un AGENTS.md con el monolito pegado como dice integrations/codex.md."""
    m = re.search(r"^[ \t]*```markdown\n(.*?)^[ \t]*```", guia, flags=re.MULTILINE | re.DOTALL)
    encabezado = re.sub(r"^[ \t]+", "", m.group(1), flags=re.MULTILINE).replace("<bloque del monolito>", "") if m else ""
    return len((encabezado + bloque_monolito(mono)).encode("utf-8"))


def bloque_empezar(texto: str) -> str | None:
    m = re.search(r"^=== INICIO ===$\n(.*?)\n^=== FIN ===$", texto, flags=re.MULTILINE | re.DOTALL)
    return m.group(1) if m else None


def validar(raiz: Path, correr_scripts: bool = True) -> list[tuple[bool, str]]:
    r: list[tuple[bool, str]] = []

    version, rv = versiones(raiz)
    r += rv

    kit = raiz / "specfounder-v2"
    coord, mono = (kit / "core" / "coordinator.md").read_text(encoding="utf-8"), (kit / "monolith" / "specfounder-v2.monolith.md").read_text(encoding="utf-8")

    # Paridad de reglas de comportamiento entre coordinator y monolito.
    for marca_coord, marca_mono in PARIDAD:
        r.append((bool(re.search(marca_coord, coord, flags=re.IGNORECASE)) and bool(re.search(marca_mono, mono, flags=re.IGNORECASE)),
                  f"paridad: la regla `{marca_coord}` está en coordinator y monolito"))

    viejos = [str(f.relative_to(raiz)) for f in [*kit.rglob("*.md"), *(raiz / "evals").rglob("*.md"), raiz / "README.md", raiz / "AYUDA.md"]
              if f.is_file() and REGLA_VIEJA.search(f.read_text(encoding="utf-8"))]
    r.append((not viejos, f"ningún documento contradice la regla de rondas (la contradicen: {', '.join(viejos[:4]) or 'ninguno'})"))
    r += distribucion(raiz)

    # EMPEZAR-AQUI sin drift respecto al monolito.
    empezar = raiz / "EMPEZAR-AQUI.md"
    if empezar.is_file():
        bloque = bloque_empezar(empezar.read_text(encoding="utf-8"))
        r.append((bloque is not None and bloque.strip() == bloque_monolito(mono).strip(),
                  "EMPEZAR-AQUI.md está al día con el monolito (si no: ./scripts/build-empezar-aqui.sh)"))
    else:
        r.append((False, "EMPEZAR-AQUI.md existe"))

    # Skills.
    siempre = 0
    skills = sorted((kit / "skills").glob("*/SKILL.md"))
    r.append((bool(skills), f"hay skills en specfounder-v2/skills (encontrados {len(skills)})"))
    for f in skills:
        texto = f.read_text(encoding="utf-8")
        fm, nombre = frontmatter(texto), f.parent.name
        d = fm.get("description", "")
        siempre += len(d.encode("utf-8"))
        lineas = len(texto.splitlines())
        r.append((fm.get("name") == nombre, f"skill {nombre}: `name` coincide con la carpeta"))
        r.append((0 < len(d) <= MAX_DESC_SKILL, f"skill {nombre}: descripción de {len(d)} caracteres (máximo {MAX_DESC_SKILL})"))
        r.append((lineas <= MAX_LINEAS_SKILL, f"skill {nombre}: {lineas} líneas (máximo {MAX_LINEAS_SKILL})"))
        r += anatomia(f.parent, f"skill {nombre}")

    # Agentes: los batch se instalan con frontmatter desde el instalador; los sombreros los referencia el coordinator.
    instalador = (raiz / "scripts" / "install-claude-code.sh")
    inst = emit_agent_del_instalador(instalador.read_text(encoding="utf-8")) if instalador.is_file() else {}
    r.append((bool(inst), "install-claude-code.sh define los sub-agentes con emit_agent"))
    requeridos = AGENTES_BATCH + ("sf-cronista",) + AGENTE_CICLO
    for nombre in requeridos:
        a = inst.get(nombre, {})
        r.append((bool(a), f"agente {nombre}: el instalador lo define con emit_agent"))
        r.append((a.get("model") and a.get("tools") and a.get("maxTurns"),
                  f"agente {nombre}: el instalador declara `model`, `tools` y `maxTurns`"))
        r.append((0 < len(a.get("desc", "")) <= MAX_DESC_AGENTE,
                  f"agente {nombre}: descripción de {len(a.get('desc', ''))} caracteres (máximo {MAX_DESC_AGENTE})"))
        siempre += len(a.get("desc", "").encode("utf-8"))
    dep = inst.get("sf-depurador", {}).get("tools", "")
    r.append(("Write" not in dep and "Edit" not in dep,
              f"agente sf-depurador: diagnostica sin Write/Edit (tools: {dep or 'sin tools'})"))
    sobran = [n for n in inst if n not in requeridos]
    r.append((not sobran, f"todos los emit_agent del instalador son agentes conocidos (sobran: {', '.join(sobran) or 'ninguno'})"))
    for nombre in AGENTES_SOMBRERO:
        r.append(((kit / "agents" / f"{nombre}.md").is_file(), f"sombrero {nombre}: existe agents/{nombre}.md"))
        r.append((f"{nombre}.md" in coord, f"sombrero {nombre}: referenciado por coordinator.md"))

    # Comandos: una variante por herramienta. Claude Code y OpenCode exigen el frontmatter
    # como lo primero del archivo; codex/cursor van precedidos de un comentario HTML de instalación.
    for cmd in COMANDOS:
        for h in HERRAMIENTAS:
            f = kit / "comandos" / f"{cmd}.{h}.md"
            texto = f.read_text(encoding="utf-8") if f.is_file() else ""
            if h in ("claude-code", "opencode"):
                r.append((texto.startswith("---"), f"comando {cmd}.{h}: existe y el frontmatter es lo primero"))
            else:
                r.append((bool(texto.strip()), f"comando {cmd}.{h}: existe y no está vacío"))

    r += cargadores(raiz, mono)

    # Superficies: la tabla de IDEs (superficies.py) y los comandos por herramienta cuentan la
    # misma historia — fail-closed: un host sin comandos declarados no tiene archivos que mantener.
    import superficies as sup
    hosts_cmd = {ide for ide, h in sup.SUPERFICIES.items() if h["comandos"]}
    r.append((hosts_cmd == set(HERRAMIENTAS),
              f"la tabla de superficies declara comandos exactamente para {', '.join(HERRAMIENTAS)} (declara: {', '.join(sorted(hosts_cmd)) or 'ninguno'})"))
    r.append((set(sup.SUPERFICIES) >= set(HERRAMIENTAS) | {"antigravity"},
              f"la tabla de superficies cubre todos los hosts (faltan: {', '.join((set(HERRAMIENTAS) | {'antigravity'}) - set(sup.SUPERFICIES)) or 'ninguno'})"))
    doc = kit / "integrations" / "SUPERFICIES.md"
    if doc.is_file():
        m = re.search(r"<!-- generado:inicio -->\n(.*?)\n<!-- generado:fin -->", doc.read_text(encoding="utf-8"), flags=re.DOTALL)
        r.append((m is not None and m.group(1).strip() == sup.tabla_md().strip(),
                  "integrations/SUPERFICIES.md tiene su tabla al día (si no: python3 scripts/superficies.py tabla)"))

    # Presupuesto de lo que se carga siempre en un proyecto destino.
    r.append((siempre <= MAX_SIEMPRE_KB * 1024,
              f"contexto que se carga siempre: {siempre / 1024:.1f} KB (máximo {MAX_SIEMPRE_KB})"))

    # Topes de tamaño del kit.
    grandes, lineas_largas = [], []
    for f in list(kit.rglob("*.md")) + [raiz / "README.md", raiz / "AYUDA.md", empezar]:
        if not f.is_file():
            continue
        texto = f.read_text(encoding="utf-8")
        if len(texto.encode("utf-8")) > MAX_KB_ARCHIVO * 1024:
            grandes.append(str(f.relative_to(raiz)))
        excedidas = [i + 1 for i, ln in enumerate(texto.splitlines()) if len(ln) > MAX_CHARS_LINEA][:1]
        if excedidas:
            lineas_largas.append(f"{f.relative_to(raiz)}:{excedidas[0]}")
    r.append((not grandes, f"ningún .md supera {MAX_KB_ARCHIVO} KB (excedidos: {', '.join(grandes[:3]) or 'ninguno'})"))
    r.append((not lineas_largas, f"ninguna línea supera {MAX_CHARS_LINEA} caracteres (excedidas: {', '.join(lineas_largas[:3]) or 'ninguna'})"))

    guia = kit / "integrations" / "codex.md"
    agents = pegado_en_agents(mono, guia.read_text(encoding="utf-8") if guia.is_file() else "")
    r.append((agents <= MAX_BYTES_AGENTS, f"el monolito pegado en AGENTS.md ocupa {agents} bytes (Codex lee {MAX_BYTES_AGENTS})"))

    # Evals.
    escenarios = sorted((raiz / "evals" / "scenarios").glob("*.md")) if (raiz / "evals" / "scenarios").is_dir() else []
    r.append((len(escenarios) >= 3, f"evals/scenarios tiene escenarios dorados (encontrados {len(escenarios)})"))

    if correr_scripts:
        scripts = [f"scripts/{s}" for s in (
            "medir_sesiones.py", "superficies.py", "instalar.py", "capacidad.py",
            "construir_plugin.py", "generar_referencia.py", "validar_kit.py", "validar_spec.py",
            "validar_preparacion.py", "tareas.py", "plan.py", "clasificar_riesgo.py", "tablero.py",
            "programa.py", "sesion.py", "spec_html.py", "riesgos.py", "observabilidad.py", "probar_instalacion.py")]
        scripts = [s for s in (*scripts, "specfounder-v2/gates/validar_commits.py") if (raiz / s).is_file()]
        with ThreadPoolExecutor() as hilos:  # cada self-test usa su propia carpeta temporal
            pruebas = hilos.map(lambda s: subprocess.run([sys.executable, str(raiz / s), "--self-test"],
                                                         capture_output=True, text=True), scripts)
            r += [(p.returncode == 0, f"{s} --self-test en verde") for s, p in zip(scripts, pruebas)]
        g = raiz / "scripts" / "generar_referencia.py"
        if g.is_file():
            p = subprocess.run([sys.executable, str(g), "--comprobar"], capture_output=True, text=True)
            r.append((p.returncode == 0, "specfounder-v2/REFERENCIA.md tiene su catálogo al día (si no: generar_referencia.py)"))
        c = raiz / "scripts" / "construir_plugin.py"
        if c.is_file() and (raiz / "plugin").is_dir():
            p = subprocess.run([sys.executable, str(c), "--comprobar"], capture_output=True, text=True)
            r.append((p.returncode == 0, "plugin/ está al día con las fuentes (si no: construir_plugin.py)"))
    return r


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        raiz = Path(d)
        kit = raiz / "specfounder-v2"
        (kit / "core").mkdir(parents=True)
        (kit / "monolith").mkdir()
        (kit / "skills" / "sf-uno").mkdir(parents=True)
        (kit / "skills" / "sf-uno" / "references").mkdir()
        (kit / "agents").mkdir()
        (kit / "comandos").mkdir()
        (kit / "skills" / "sf-uno" / "SKILL.md").write_text('---\nname: sf-uno\ndescription: "corta"\n---\n\n[ref](references/g.md)\n', encoding="utf-8")
        (kit / "skills" / "sf-uno" / "references" / "g.md").write_text("# g\n", encoding="utf-8")
        reglas = ("CHECKPOINT (inviolable). Las aprobaciones van siempre solas. IGUALDAD SEMÁNTICA. Máximo 2 párrafos archivo:línea journal.md <corte_por_fase> <programa> "
                  "8 módulos o más, nunca el SPEC de otro módulo, BLOQUES OPCIONALES (solo código, siempre después de emitir). ")
        reglas += " · ".join(re.sub(r"\\(.)", r"\1", marca) for par in PARIDAD[-6:] for marca in par)
        coord = f"# Coordinator\n\n> **Versión:** 2.1.0\n\n{reglas}\n"
        for s in AGENTES_SOMBRERO:
            (kit / "agents" / f"{s}.md").write_text(f"# {s}\n", encoding="utf-8")
            coord += f"\nSombrero: ../agents/{s}.md\n"
        (kit / "core" / "coordinator.md").write_text(coord, encoding="utf-8")
        (kit / "monolith" / "specfounder-v2.monolith.md").write_text(
            f"# Monolito\n\n```\n{reglas}\n</fin>\n```\n", encoding="utf-8")
        (raiz / "README.md").write_text("<!-- VERSION:START -->\n**Versión actual:** `v2.1.0` (hoy)\n<!-- VERSION:END -->\n", encoding="utf-8")
        (raiz / "CHANGELOG.md").write_text("# CHANGELOG\n\n## v2.1.0 (hoy)\n\n## v2.0.0\n", encoding="utf-8")
        (raiz / "RELEASE-NOTES.md").write_text("# Notas de versión — v2.1.0 (hoy)\n", encoding="utf-8")
        (kit / "persistence" / "templates").mkdir(parents=True)
        (kit / "persistence" / "templates" / "session.template.md").write_text('---\nspec_founder_version: "2.1.0"\n---\n', encoding="utf-8")
        (raiz / "EMPEZAR-AQUI.md").write_text(f"intro\n\n=== INICIO ===\n{reglas}\n</fin>\n=== FIN ===\n", encoding="utf-8")
        (raiz / "scripts").mkdir()
        (raiz / "scripts" / "install-claude-code.sh").write_text(
            'emit_agent "sf-explorer" "sonnet" "Read" "40" "Explora una dimensión con evidencia." "explorer.md"\n'
            'emit_agent "sf-verifier" "inherit" "Read" "40" "Refuta inferencias." "verifier.md"\n'
            'emit_agent "sf-analista-riesgos" "inherit" "Write" "40" "Borrador de riesgos." "analista-riesgos.md"\n'
            'emit_agent "sf-emitter" "haiku" "Write" "50" "Emite artefactos." "emitter.md"\n'
            'emit_agent "sf-cronista" "haiku" "Bash" "6" "Resume el tablero." "cronista.md"\n'
            'emit_agent "sf-implementador" "sonnet" "Write, Edit" "45" "Implementa una tarea TG-n." "implementador.md"\n'
            'emit_agent "sf-evaluador-calidad" "inherit" "Read" "30" "Revisa un diff contra los SC." "evaluador-calidad.md"\n'
            'emit_agent "sf-revisor-seguridad" "inherit" "Read" "30" "Busca lo explotable." "revisor-seguridad.md"\n'
            'emit_agent "sf-refutador" "sonnet" "Read" "20" "Intenta romper el cambio." "refutador.md"\n'
            'emit_agent "sf-depurador" "sonnet" "Read, Bash" "40" "Diagnostica la causa raíz." "depurador.md"\n'
            'emit_agent "sf-documentador" "haiku" "Read" "25" "Propone parches mínimos de docs." "documentador.md"\n', encoding="utf-8")
        (raiz / "evals" / "scenarios").mkdir(parents=True)
        for s in ("a", "b", "c"):
            (raiz / "evals" / "scenarios" / f"{s}.md").write_text("x", encoding="utf-8")
        cargador = "Léelo ENTERO, hasta `</fin>`, y guarda con sesion.py guardar.\n"
        for cmd in COMANDOS:
            for h in HERRAMIENTAS:
                (kit / "comandos" / f"{cmd}.{h}.md").write_text(f"---\n---\n{cargador}", encoding="utf-8")
        (raiz / "INICIAR.md").write_text(cargador, encoding="utf-8")
        (raiz / "scripts" / "instalar.py").write_text(f'PUNTERO_AGENTS = """{cargador}"""\n', encoding="utf-8")
        # sin REFERENCIA.md ni scripts: correr_scripts=False en la primera pasada
        ok = [m for good, m in validar(raiz, False) if not good]
        assert not ok, ok

        # El encabezado de la guía de Codex también cuenta, y los acentos ocupan dos bytes.
        guia = "1. Pega:\n   ```markdown\n   # Título\n\n   <bloque del monolito>\n   ```\n"
        assert pegado_en_agents("x\n```\nsí\n```\n", guia) == len("# Título\n\n\n".encode("utf-8")) + 3 == pegado_en_agents("```\nsí\n```\n", "") + 12

        # Rompe cosas y verifica que cada fallo aparece.
        (kit / "skills" / "sf-dos").mkdir()
        (kit / "skills" / "sf-dos" / "SKILL.md").write_text(
            "---\nname: otro\ndescription: " + "x" * 400 + "\n---\n[roto](references/no.md)\n\n## Paradas\n- " + "y" * 1600 + "\n", encoding="utf-8")
        (raiz / "README.md").write_text("<!-- VERSION:START -->\n**Versión actual:** `v1.0.0` (hoy)\n<!-- VERSION:END -->\n", encoding="utf-8")
        (raiz / "EMPEZAR-AQUI.md").write_text("=== INICIO ===\nviejo\n=== FIN ===\n", encoding="utf-8")
        (kit / "comandos" / "ayuda.cursor.md").unlink()
        (kit / "comandos" / "retomar.codex.md").write_text(cargador.replace("</fin>", "</antes>"), encoding="utf-8")
        (raiz / "INICIAR.md").write_text(cargador.replace("ENTERO", "ya"), encoding="utf-8")
        mono = kit / "monolith" / "specfounder-v2.monolith.md"
        mono.write_text(mono.read_text(encoding="utf-8").replace("```\n", "```\n" + "relleno\n" * 4096, 1).replace("5 Arquitectura", "5 Forma"), encoding="utf-8")
        (raiz / "scripts" / "instalar.py").write_text(f'# {cargador}PUNTERO_AGENTS = """Léelo ENTERO, hasta `</fin>`."""\n', encoding="utf-8")
        fallos = " | ".join(m for good, m in validar(raiz, False) if not good)
        for esperado in ("CHANGELOG abre con la versión 1.0.0 (abre con 2.1.0)", "session.template.md declara la versión 1.0.0 (dice 2.1.0)",
                         "skill sf-dos: `name` coincide", "skill sf-dos: descripción de 400",
                         "rotos: references/no.md", "EMPEZAR-AQUI.md está al día",
                         "comando ayuda.cursor: existe",
                         "cargador retomar.codex.md: pide leer el monolito entero y guardar con el script (falta: el final `</fin>`)",
                         "el monolito pegado en AGENTS.md ocupa 33", "paridad: la regla `4 Flujos de usuario · 5 Arquitectura",
                         "INICIAR.md: pide leer el monolito entero y guardar con el script (falta: leerlo ENTERO)",
                         "instalar.py: pide leer el monolito entero y guardar con el script (falta: `sesion.py guardar`)"):
            assert esperado in fallos, (esperado, fallos)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    raiz = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    resultados = validar(raiz)
    fallos = [m for ok, m in resultados if not ok]
    for m in fallos:
        print(f"✗ {m}")
    presupuesto = next((m for _, m in resultados if m.startswith("contexto que se carga siempre")), "")
    if fallos:
        print(f"\nFAIL: {len(fallos)} de {len(resultados)} comprobaciones en rojo", file=sys.stderr)
        return 1
    print(f"PASS: {len(resultados)} comprobaciones · {presupuesto}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
