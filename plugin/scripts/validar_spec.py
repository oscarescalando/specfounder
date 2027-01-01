#!/usr/bin/env python3
"""validar_spec.py — gate G1 de SpecFounder: valida la forma y completitud del spec neutral (sin modelo).

Uso:
  validar_spec.py [RUTA]              proyecto (<ruta>/.specfounder/SPEC.draft.md + CONTEXT.draft.md si existe)
                                      o carpeta de módulo (<ruta>/SPEC.draft.md, modo programa). Sin borrador,
                                      el spec ya emitido: <ruta>/SPEC.md + CONTEXT.md
  validar_spec.py --spec ARCHIVO      valida un archivo de spec concreto (p. ej. un SPEC.md ya emitido); `--spec` sobra
                                      si termina en .md
  validar_spec.py --self-test

Comprueba (checklist de sf-validate, versión determinista — el checklist deja de estar copiado en prosa):
  - sin placeholders `{{...}}` ni marcadores `TBD|por definir|pendiente de definir`, ni frases de un
    borrador a medias («en construcción», «se decidirá en la sección 5»), fuera de bloques de código
  - las 6 secciones numeradas (`## 1.` … `## 6.`) presentes — los perfiles de dominio renombran etiquetas, no números —
    y escritas: ninguna sección, módulo ni flujo vacío o solo con «pendiente», ni frases de la plantilla sin rellenar
  - la Visión (sección 1) tiene máximo 2 párrafos
  - ≥ 2 criterios de éxito (SC-n)
  - fuera de alcance con ≥ 1 ítem
  - ≥ 1 módulo con Prioridad: P1 (dentro de un módulo del programa basta un área con P1, P2 o P3) y cada flujo declara
    su error path; en una obra (novela, serie de imágenes, guion) no, porque su spec no lleva ni prioridades ni flujos
  - si todos los módulos son P1, avisa sin fallar: nadie ha dicho por dónde empezar
  - topes: spec ≤ 80 KB, ninguna línea > 1.500 caracteres
  - glosario: un proyecto en borrador tiene al menos un término (en CONTEXT.draft.md o en el CONTEXT.md ya emitido), y
    todo término definido en CONTEXT aparece en el SPEC, sin mirar mayúsculas ni plurales (en un módulo no se comprueba:
    el glosario es de todo el programa)

Exit 0 PASS · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from programa import terminos  # noqa: E402

MAX_KB, MAX_CHARS_LINEA = 80, 1500
CODIGO = re.compile(r"`[^`]*`")
DE_OBRA = re.compile(r"""^(?:domain|methodology):\s*["']?(?:novela|serie-imagenes|guion-video|creative-bible)\b""", re.MULTILINE)
NORTE_DE_OBRA = r"\*\*(?:Visión|Premisa|Concepto|Logline)[^*\n]*\*\*:?|^###\s+(?:Visión|Premisa|Concepto|Logline).*$"
TERMINO = re.compile(r"^\s*[-*]?\s*\*\*(.+?)\*\*", re.MULTILINE)
# Lo que en spec.template.md está por rellenar. Un corchete cualquiera vale: el formato de los errores los lleva, y
# «[nombre]» puede ser la variable de un mensaje; solo es un hueco donde lo trae la plantilla.
DE_PLANTILLA = re.compile(r"""^\#\#\#\ Módulo:\ \[nombre\] | \*\*\[Rol\]:\*\* | \[(?:Nombre\ de\ la\ acción|acción\ \d|Error\ en\ paso\ N|p\.\ ej\.[^\]\n]*|Qué\ NO\ hace\ esta[^\]\n]*|Lo\ que\ se\ da\ por\ cierto[^\]\n]*)\]
    |^[ \t]*(?:[-*]|\d+\.)[ \t]+(?:El\ usuario(?:\ puede)?|El\ sistema(?:\ automáticamente)?)?…[ \t]*$
    |\((?:web\ /\ móvil\ /\ ambos\ /\ servicio|propio\ /\ BaaS\ /\ serverless|SQL\ /\ NoSQL\ /\ híbrido|propia\ /\ OAuth\ /\ SAML)\)""", re.MULTILINE | re.VERBOSE)
EXPLICACION = re.compile(r"^\*(?![*\s])(?:[^\n]|\n(?!\n))*?(?<!\*)\*[ \t]*$", re.MULTILINE)  # la cursiva que va bajo el título de una sección
# Una línea que no dice nada: un título, un separador, un campo o una fila en blanco, o «pendiente» y lo que le siga.
# «Pendiente de pago» sí dice algo, y una lista de estados con «Pendiente:» lleva además los otros.
SIN_DECIR = re.compile(r"""\s*(?:\#.*|-{3,}|[|\s:-]*|(?:[-*]|\d+\.)?\s*\*\*[^*]+:\*\*|\W*(?:sin\ detallar|por\ (?:detallar|concretar|completar)
    |pendiente(?=\W*$|\s*[:.,;(—–-]|\s+de\s+(?:detallar|concretar|completar|la\ entrevista|la\ ronda|S\d)))\b.*)\s*""", re.IGNORECASE | re.VERBOSE)

A_MEDIAS = re.compile(r"borrador en construcción|pendientes? de la entrevista|se (?:decidirá|definirá|concretará|detallará)n? en la sección \d", re.IGNORECASE)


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


def es_obra(spec_f: Path) -> bool:
    """Lo dice el session.md que acompaña al borrador."""
    f = spec_f.parent / "session.md"
    return f.is_file() and bool(DE_OBRA.search(f.read_text(encoding="utf-8").split("\n---", 1)[0]))


def cabos_sueltos(texto: str) -> list[str]:
    return sorted(set(re.findall(r"\b(TBD|por definir|pendiente de definir)\b", sin_codigo(texto), flags=re.IGNORECASE)))


def sin_escribir(texto: str) -> bool:
    """¿Está en blanco, o solo lleva «pendiente» y lo que trae la plantilla?"""
    return all(SIN_DECIR.fullmatch(ln) or DE_PLANTILLA.search(ln) for ln in EXPLICACION.sub("", texto).split("\n"))


def apartados_sin_escribir(texto: str) -> list[str]:
    """Los `### Módulo: …` o `### Flujo: …` de una sección que solo tienen el título."""
    partes = re.split(r"^###[ \t]+(.*)$", texto, flags=re.MULTILINE)[1:]
    return [re.split(r"\s+[—–(-]", t.split(":", 1)[-1].strip())[0] for t, cuerpo in zip(partes[::2], partes[1::2]) if sin_escribir(cuerpo)]


def enumerar(nombres: list[str]) -> str:
    return ", ".join(nombres[:6]) + (f" y {len(nombres) - 6} más" if len(nombres) > 6 else "")


def prioridades(spec: str) -> list[str]:
    return re.findall(r"Prioridad:\s*(P[123])\b", spec)


def todo_p1(spec: str) -> str:
    """Un aviso y no un fallo: puede ser lo que quiere el usuario, pero hay que habérselo preguntado."""
    ps = prioridades(spec)
    return (f"los {len(ps)} módulos son P1 y así el plan no sabe por dónde empezar: pregunta con cuáles lanzaría si solo diera tiempo "
            "a la mitad. Si el usuario ya lo ha decidido, sigue") if len(ps) > 1 and set(ps) == {"P1"} else ""


def de_seccion(spec: str, n: int, modulo: bool = False, obra: bool = False) -> list[tuple[bool, str]]:
    """Lo que se pide a una sección en concreto: la Visión, los criterios y el alcance (1), las prioridades (3) y los flujos (4)."""
    r: list[tuple[bool, str]] = []
    if obra and n > 1:
        return r
    if n == 1:
        s1 = seccion(spec, 1)
        if s1:
            m = re.search(NORTE_DE_OBRA if obra else r"\*\*Visión[^*\n]*\*\*:?|^###\s+Visión.*$", s1, flags=re.MULTILINE)
            vision = s1[m.end():] if m else s1
            vision = re.split(r"^###|^- \*\*", vision, maxsplit=1, flags=re.MULTILINE)[0]
            parrafos = [p for p in re.split(r"\n\s*\n", vision.strip()) if p.strip()]
            r.append((0 < len(parrafos) <= 2, f"la Visión tiene {len(parrafos)} párrafos (máximo 2)"))
        else:
            r.append((False, "la Visión tiene párrafos (sección 1 ausente)"))

        scs = re.findall(r"\*\*SC-\d+", spec)
        r.append((len(scs) >= 2, f"criterios de éxito SC-n: {len(scs)} (mínimo 2)"))

        bloque_fuera = re.search(r"Fuera de alcance.*?(?=^###|^## |\Z)", s1, flags=re.MULTILINE | re.DOTALL)
        items = len(re.findall(r"^\s*-\s+\S", bloque_fuera.group(0), flags=re.MULTILINE)) if bloque_fuera else 0
        r.append((items >= 1, f"fuera de alcance con ítems: {items} (mínimo 1)"))
    elif n == 3:
        # Un módulo P3 del programa no tiene por qué contener nada P1: su prioridad está en el contrato.
        ps = prioridades(spec) if modulo else [p for p in prioridades(spec) if p == "P1"]
        r.append((len(ps) >= 1, f"módulos con Prioridad: {'P1, P2 o P3' if modulo else 'P1'}: {len(ps)} (mínimo 1)"))
        mudos = apartados_sin_escribir(seccion(spec, 3))
        r.append((not mudos, f"cada módulo dice qué hace (sin escribir: {enumerar(mudos) or 'ninguno'})"))
    elif n == 4:
        flujos = re.findall(r"^###?\s+Flujo[^\n]*\n(.*?)(?=^###|^## |\Z)", spec, flags=re.MULTILINE | re.DOTALL)
        sin_error = [i + 1 for i, f in enumerate(flujos) if not re.search(r"\berror\b|\bfallo\b|\bfallback\b", f, flags=re.IGNORECASE)]
        r.append((bool(flujos) and not sin_error,
                  f"cada flujo declara su error path ({len(flujos)} flujos; sin error path: {sin_error or 'ninguno'})"
                  + (" — formato: «- **[Error en paso N: causa]:** El sistema…»" if sin_error else "") if flujos
                  else "hay al menos un flujo de usuario"))
        mudos = apartados_sin_escribir(seccion(spec, 4))
        r.append((not mudos, f"cada flujo tiene sus pasos (sin escribir: {enumerar(mudos) or 'ninguno'})"))
    return r


def falta_en(spec: str, n: int, modulo: bool = False, obra: bool = False) -> list[str]:
    """Lo que G1 rechazaría hoy de la sección `n`: lo usa sesion.py cuando se da por cerrada."""
    texto = seccion(spec, n)
    if not texto.strip():
        return ["no está"]
    cabos, restos = cabos_sueltos(texto), DE_PLANTILLA.search(sin_codigo(texto))
    if not cabos and sin_escribir(texto):
        return ["está sin escribir"]
    return [m for bien, m in de_seccion(spec, n, modulo, obra) if not bien] + ([f"dice «{cabos[0]}»"] if cabos else []) \
        + ([f"queda de la plantilla «{restos.group(0).strip()}»"] if restos else [])


def validar(spec: str, contexto: str = "", modulo: bool = False, obra: bool = False) -> list[tuple[bool, str]]:
    r: list[tuple[bool, str]] = []
    cuerpo = sin_codigo(spec)

    placeholders = sorted(set(re.findall(r"\{\{[^}]*\}\}", cuerpo)))
    r.append((not placeholders, f"sin placeholders {{{{…}}}} (encontrados: {', '.join(placeholders[:3]) or 'ninguno'})"))
    cabos = cabos_sueltos(spec) + list(dict.fromkeys(A_MEDIAS.findall(cuerpo)))  # lo segundo, cierto al empezar, ya no lo es al cerrar
    r.append((not cabos, f"sin cabos sueltos «TBD/por definir» (encontrados: {', '.join(cabos[:3]) or 'ninguno'})"))
    restos = list(dict.fromkeys(m.group(0).strip() for m in DE_PLANTILLA.finditer(cuerpo)))
    r.append((not restos, f"sin frases de la plantilla por rellenar (encontradas: {' · '.join(restos[:3]) or 'ninguna'})"))

    faltan = [n for n in range(1, 7) if not seccion(spec, n)]
    r.append((not faltan, f"las 6 secciones numeradas están presentes (faltan: {faltan or 'ninguna'})"))
    mudas = [n for n in range(1, 7) if n not in faltan and sin_escribir(seccion(spec, n))]
    r.append((not mudas, f"cada sección dice algo (sin escribir: {mudas or 'ninguna'})"))
    r += [x for n in (1, 3, 4) for x in de_seccion(spec, n, modulo, obra)]

    kb = len(spec.encode("utf-8")) / 1024
    r.append((kb <= MAX_KB, f"tamaño del spec: {kb:.0f} KB (máximo {MAX_KB})"))
    larga = next((i + 1 for i, ln in enumerate(spec.splitlines()) if len(ln) > MAX_CHARS_LINEA), None)
    r.append((larga is None, f"ninguna línea supera {MAX_CHARS_LINEA} caracteres" + (f" (primera: línea {larga})" if larga else "")))

    if contexto:
        definidos = TERMINO.findall(contexto)
        en_plano = plano(spec)
        huerfanos = sorted({t for t in (d.strip().rstrip(":") for d in definidos) if t and t not in spec and not se_usa(t, en_plano)})
        r.append((not huerfanos, f"todo término del glosario aparece en el spec (huérfanos: {', '.join(huerfanos[:4]) or 'ninguno'})"))
    return r


def plano(t: str) -> str:
    """Sin acentos ni mayúsculas, para comparar."""
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def se_usa(termino: str, en_plano: str) -> bool:
    """¿Sale el término en ese texto, ya en plano? Dentro de una frase va en minúsculas y a menudo en plural."""
    palabras = [f"{re.escape(p[:-1])}(?:z|ces)" if p.endswith("z") else f"{re.escape(p)}(?:s|es)?" for p in plano(termino).split()]
    return bool(re.search(r"(?<!\w)" + r"\s+".join(palabras) + r"(?!\w)", en_plano))


def con_terminos(f: Path) -> bool:
    """¿Define algo este glosario? Al rehacer parte de un spec puede bastar el que ya se emitió."""
    return f.is_file() and terminos(f.read_text(encoding="utf-8")) > 0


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
    import contextlib
    import io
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

    igual = bueno.replace("Prioridad: P2", "Prioridad: P1")
    assert "los 2 módulos son P1" in todo_p1(igual) and not todo_p1(bueno) and not todo_p1(sin_p1) and not todo_p1("Prioridad: P1")
    assert all(ok for ok, _ in validar(igual)), "es un aviso, no un fallo"

    # Lo mismo, sección por sección: es lo que mira sesion.py al dar una por cerrada.
    assert [falta_en(bueno, n) for n in range(1, 7)] == [[]] * 6
    assert falta_en(bueno.replace("## 5. Arquitectura\n- **Plataforma:** web\n", "## 5. Arquitectura\n"), 5) == ["no está"]
    assert falta_en(bueno.replace("## 4. Flujos", "## Flujos"), 4) == ["no está"]
    assert falta_en(bueno.replace("**Plataforma:** web", "**Plataforma:** por definir"), 5) == ["dice «por definir»"]
    assert "sin error path: [1]" in falta_en(bueno.replace("- **[Error en paso 1]:** El sistema muestra que no hay conexión\n", ""), 4)[0]
    assert falta_en(sin_p1, 3) and not falta_en(sin_p1, 3, modulo=True)

    # Dar por cerrado lo que nadie ha escrito: la sección está, pero solo dice «pendiente» o lo que trae la plantilla.
    def con(viejo: str, nuevo: str) -> str:
        assert bueno.count(viejo) == 1, viejo
        return bueno.replace(viejo, nuevo)
    gastos, reportes = "- El usuario puede registrar un gasto\n", "- El sistema calcula el saldo\n"
    for nada in ("- Pendiente: comportamiento detallado (S3.R2). Orden de llegada.\n", "pendiente\n", "- **PENDIENTE**\n", "(pendiente de la entrevista)\n",
                 "- **Pantallas:**\n\n---\n", "- …\n", "- El sistema automáticamente…\n", ""):
        texto = con(gastos, nada)
        assert any("sin escribir: Gastos" in m for m in falta_en(texto, 3)) and any("sin escribir: Gastos)" in m for ok, m in validar(texto) if not ok), nada
        assert falta_en(texto.replace(reportes, nada), 3)[0] == "está sin escribir", nada
    for algo in ("- Pendiente de pago: el sistema avisa al tercer día\n", "- **Pendiente:** el dueño no ha contestado\n- **Aceptado:** se puede recoger\n",
                 "- Los pendientes se ven primero\n", "- [Reglas de reparto](reglas.md)\n", "- El usuario puede… o no, elegir fecha\n"):
        assert not falta_en(con(gastos, algo), 3) and all(ok for ok, _ in validar(con(gastos, algo))), algo
    a_medias = con("### Flujo: Registrar gasto\n", "### Flujo: Saldar\n- Pendiente: pasos y error\n\n### Flujo: Registrar gasto\n")
    assert "cada flujo tiene sus pasos (sin escribir: Saldar)" in falta_en(a_medias, 4)
    assert falta_en(con("- **Plataforma:** web", "pendiente"), 5) == ["está sin escribir"] == falta_en(con("- **Concurrencia:** 50 usuarios", "- **Concurrencia:**"), 6)
    assert falta_en(con("- **Plataforma:** web", "- **Plataforma:** web\n- **Backend:** (propio / BaaS / serverless)"), 5) == ["queda de la plantilla «(propio / BaaS / serverless)»"]
    assert any("por rellenar (encontradas: (propio / BaaS / serverless))" in m for ok, m in
               validar(con("- **Plataforma:** web", "- **Plataforma:** web\n- **Backend:** (propio / BaaS / serverless)")) if not ok)
    assert any("sin escribir: [5]" in m for ok, m in validar(con("- **Plataforma:** web", "pendiente")) if not ok)
    plantilla = Path(__file__).resolve().parent.parent / "specfounder-v2" / "persistence" / "templates" / "spec.template.md"
    if plantilla.is_file():  # en un proyecto no está en ese sitio; aquí avisa si la plantilla cambia y DE_PLANTILLA no
        texto = plantilla.read_text(encoding="utf-8")
        assert all(falta_en(texto, n) and not falta_en(bueno, n) for n in range(1, 7)), [falta_en(texto, n) for n in range(1, 7)]
        sueltas = [ln for ln in EXPLICACION.sub("", texto).split("\n") if re.search(r"…|\[[^\]]+\]|\(.* / .*\)", ln) and not DE_PLANTILLA.search(ln)]
        assert all(ln.startswith(("|", "- **Contrato", "- **Concurrencia", "### APIs")) for ln in sueltas), sueltas

    # Una obra no lleva prioridades ni flujos, y su Visión se llama como diga su perfil; lo demás se le pide igual.
    obra = bueno.replace("**Visión (≤ 2 párrafos):**", "**Premisa:**").replace(" — Prioridad: P1", "").replace("### Flujo: Registrar gasto", "### Acto I")
    assert all(ok for ok, _ in validar(obra, obra=True)) and not any(falta_en(obra, n, obra=True) for n in range(1, 7))
    assert [m for ok, m in validar(obra) if not ok] == ["la Visión tiene 0 párrafos (máximo 2)", "módulos con Prioridad: P1: 0 (mínimo 1)",
                                                        "hay al menos un flujo de usuario"]
    assert [m for ok, m in validar(obra.replace("**SC-2:**", "**Otro:**"), obra=True) if not ok] == ["criterios de éxito SC-n: 1 (mínimo 2)"]

    # Lo que era cierto al empezar el borrador no puede llegar al spec emitido
    for resto in ("> Borrador en construcción: las secciones 2 a 6 están pendientes de la entrevista.", "- El acceso se decidirá en la sección 5.",
                  "- Los roles se detallarán en la sección 2."):
        assert [m for ok, m in validar(bueno.replace("## 1.", f"{resto}\n\n## 1.", 1)) if not ok][0].startswith("sin cabos sueltos"), resto
    for dicho in ("- Variables del mensaje: [nombre], [deuda] y [Rol].", "- El pedido queda pendiente de la entrega.", "- El precio se definirá en cada sección del catálogo.", "- El borrador se guarda solo."):
        assert all(ok for ok, _ in validar(bueno.replace("## 1.", f"{dicho}\n\n## 1.", 1))), dicho

    def correr(*args) -> tuple[int, str]:
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
            codigo = main(["validar_spec.py", *map(str, args)])
        return codigo, salida.getvalue()

    with tempfile.TemporaryDirectory() as d:
        p, sf = Path(d), Path(d) / ".specfounder"
        sf.mkdir()
        (sf / "SPEC.draft.md").write_text(bueno, encoding="utf-8")
        for contexto in (None, "# Demo\n\n## Lenguaje\n"):  # sin glosario, o con el archivo y ni un término
            if contexto:
                (sf / "CONTEXT.draft.md").write_text(contexto, encoding="utf-8")
            codigo, salida = correr(p)
            assert codigo == 1 and "el glosario no tiene ningún término" in salida and "1 de " in salida, salida
        (p / "CONTEXT.md").write_text("**Gasto**:\nMovimiento de dinero.\n", encoding="utf-8")
        assert correr(p)[0] == 0, "al rehacer parte de un spec vale el glosario ya emitido"
        (p / "CONTEXT.md").unlink()
        (sf / "CONTEXT.draft.md").write_text("| Término | Qué es |\n|---|---|\n| **Gasto** | Movimiento de dinero |\n", encoding="utf-8")
        assert correr(p)[0] == 0, "un glosario en tabla también lo es"
        (sf / "CONTEXT.draft.md").write_text("**Gasto**:\nMovimiento de dinero.\n_Evitar_: pago\n\n**Hucha**:\nDinero común.\n", encoding="utf-8")
        assert correr(p)[0] == correr(sf)[0] == correr("--spec", sf / "SPEC.draft.md")[0] == correr(sf / "SPEC.draft.md")[0] == 1
        assert "huérfanos: Hucha" in correr(sf / "SPEC.draft.md")[1], "el borrador se valida con su glosario, se pida como se pida"
        (sf / "CONTEXT.draft.md").write_text("**Gasto**:\nMovimiento de dinero.\n_Evitar_: pago\n", encoding="utf-8")
        assert correr(p)[0] == 0, correr(p)
        # Un módulo usa el glosario del programa, y un spec ya emitido pudo cerrarse sin él.
        modulo = sf / "modulos" / "ventas"
        modulo.mkdir(parents=True)
        (modulo / "SPEC.draft.md").write_text(sin_p1, encoding="utf-8")
        (p / "emitido").mkdir()
        (p / "emitido" / "SPEC.md").write_text(bueno, encoding="utf-8")
        assert correr(modulo)[0] == correr(modulo / "SPEC.draft.md")[0] == correr(p / "emitido")[0] == correr(p / "emitido" / "SPEC.md")[0] == 0
        for carpeta, avisa in ((p / "emitido" / "SPEC.md", True), (modulo / "SPEC.draft.md", False)):
            carpeta.write_text(igual, encoding="utf-8")
            codigo, salida = correr(carpeta)
            assert codigo == 0 and ("· aviso: los 2 módulos son P1" in salida) == avisa, (carpeta, salida)
        # La obra se reconoce por la sesión que acompaña al borrador.
        (sf / "SPEC.draft.md").write_text(obra, encoding="utf-8")
        for cabecera, esperado in (('domain: "software"\nmethodology: "generic-sdd"', 1), ('domain: "novela"', 0), ("domain: custom\nmethodology: creative-bible", 0)):
            (sf / "session.md").write_text(f"---\n{cabecera}\n---\n\ndomain: novela\n", encoding="utf-8")
            assert correr(p)[0] == esperado, cabecera
        assert correr("--help")[0] == correr(p, "-h")[0] == 0 and "Uso:" in correr("--help")[1]
        assert correr("--spec")[0] == 2 and correr(p / "nada.md") == (1, f"✗ no existe {(p / 'nada.md').resolve()}\n")

    # Un término se usa en minúsculas, en plural y con el acento que toque; otra palabra que empiece igual no cuenta
    for termino, frase, usado in (("Transferencia sugerida", "el sistema muestra las transferencias\nsugeridas", True), ("Edición", "dos ediciones", True),
                                  ("Luz", "las luces", True), ("Grupo", "un **grupo**.", True), ("Ana", "de la mañana, un análisis", False), ("Pago", "pagador", False)):
        assert se_usa(termino, plano(frase)) == usado, (termino, frase)
        sobra = [m for bien, m in validar(f"{bueno}\n{frase}\n", f"**{termino}**:\nAlgo.\n") if not bien and "huérfanos" in m]
        assert bool(sobra) != usado, (termino, frase, sobra)

    malo = bueno.replace("## 5. Arquitectura", "## 5. Arquitectura pendiente de definir", 1)
    malo = malo.replace("{{placeholder}}", "", 1).replace("- **[Error en paso 1]:** El sistema muestra que no hay conexión", "", 1)
    malo = malo.replace("### Módulo: Gastos — Prioridad: P1", "### Módulo: Gastos — Prioridad: P2", 1)
    malo = malo.replace("- **SC-1:** registrar un gasto toma < 30s\n- **SC-2:**", "- **SC-1:**", 1)
    malo = "{{plantilla}} " + malo
    malo = malo.replace("El saldo es siempre exacto y visible.\n\nSaldar", "El saldo es visible.\n\nSaldar\n\nY además\n\notro párrafo más\n\ny otro más", 1)
    fallos = " | ".join(m for good, m in validar(malo, "- **Grupo:** conjunto\n- **Hucha:** no aparece en el spec\n") if not good)
    for esperado in ("sin placeholders", "criterios de éxito SC-n: 1", "módulos con Prioridad: P1: 0",
                     "sin error path", "la Visión tiene 5 párrafos", "sin cabos sueltos",
                     "huérfanos: Hucha"):
        assert esperado in fallos, (esperado, fallos)
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--self-test" in args:
        return self_test()
    if "--help" in args or "-h" in args:
        print(__doc__)
        return 0
    if args and args[0].endswith(".md"):
        args.insert(0, "--spec")
    spec, contexto, error, ruta, f = "", "", "", Path(args[0] if args else ".").expanduser().resolve(), None
    if "--spec" in args:
        i = args.index("--spec")
        if i + 1 >= len(args):
            print(__doc__, file=sys.stderr)
            return 2
        f = Path(args[i + 1]).expanduser().resolve()
        ruta = f.parent
    if ruta.name == ".specfounder":  # el borrador del proyecto, no la carpeta de un módulo
        ruta = ruta.parent
    if f and f != localizar(ruta)[0]:
        spec, error = (f.read_text(encoding="utf-8"), "") if f.is_file() else ("", f"no existe {f}")
    else:
        spec, contexto, error = cargar(ruta)
        f = localizar(ruta)[0]
    if error:
        print(f"✗ {error}", file=sys.stderr)
        return 1
    if not spec:
        print("✗ el spec está vacío", file=sys.stderr)
        return 1
    modulo = es_modulo(ruta)
    resultados = validar(spec, contexto, modulo, es_obra(f))
    if f.name == "SPEC.draft.md" and not modulo and not (terminos(contexto) or con_terminos(ruta / "CONTEXT.md")):
        resultados.append((False, "el glosario no tiene ningún término en negrita, como en context.template.md: define en CONTEXT.draft.md "
                                  "los módulos, roles y objetos que nombra el usuario, con sus sinónimos en _Evitar_"))
    fallos = [m for ok, m in resultados if not ok]
    for m in fallos:
        print(f"✗ {m}")
    if not modulo and todo_p1(spec):
        print(f"· aviso: {todo_p1(spec)}")
    if fallos:
        print(f"\nFAIL (G1): {len(fallos)} de {len(resultados)} comprobaciones en rojo · {f}", file=sys.stderr)
        return 1
    print(f"PASS (G1): {len(resultados)} comprobaciones · {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
