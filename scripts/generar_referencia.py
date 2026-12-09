#!/usr/bin/env python3
"""generar_referencia.py — escribe el catálogo de specfounder-v2/REFERENCIA.md a partir del propio kit, sin modelo.

El catálogo (skills, agentes, comandos, dominios, metodologías y scripts) sale del frontmatter de
cada skill, de la cabecera de cada agente y del docstring de cada script. Lo escrito a mano en
REFERENCIA.md, fuera de las marcas `<!-- generado:inicio -->` y `<!-- generado:fin -->`, no se toca.

Uso:
  generar_referencia.py              reescribe el bloque generado de specfounder-v2/REFERENCIA.md
  generar_referencia.py --comprobar  exit 1 si el bloque no está al día
  generar_referencia.py --self-test

Exit: 0 bien · 1 desactualizado o sin marcas · 2 uso incorrecto.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validar_kit import AGENTES_BATCH, COMANDOS, HERRAMIENTAS, emit_agent_del_instalador, frontmatter  # noqa: E402

INICIO, FIN = "<!-- generado:inicio -->", "<!-- generado:fin -->"


def celda(t: str) -> str:
    return t.replace("|", "\\|").replace("\n", " ").strip()


def primera_linea(texto: str, patron: str) -> str:
    m = re.search(patron, texto, flags=re.MULTILINE)
    return celda(m.group(1)) if m else "—"


def skills(carpeta: Path) -> list[str]:
    filas = ["| Skill | Qué hace y cuándo | Líneas | Referencias |", "|---|---|:-:|---|"]
    for f in sorted(carpeta.glob("*/SKILL.md")):
        texto = f.read_text(encoding="utf-8")
        fm = frontmatter(texto)
        extras = []
        if (f.parent / "references").is_dir():
            extras += [f"`{p.name}`" for p in sorted((f.parent / "references").glob("*")) if p.is_file()]
        if (f.parent / "scripts").is_dir():
            extras += [f"`{p.name}`" for p in sorted((f.parent / "scripts").glob("*"))]
        filas.append(f"| `{f.parent.name}` | {celda(fm.get('description', ''))} | {len(texto.splitlines())} | {', '.join(extras) or '—'} |")
    return filas


def agentes(kit: Path) -> list[str]:
    inst = emit_agent_del_instalador((kit.parent / "scripts" / "install-claude-code.sh").read_text(encoding="utf-8"))
    filas = ["| Agente | Rol | Modelos donde se instala | `maxTurns` |", "|---|---|---|:-:|"]
    for f in sorted((kit / "agents").glob("*.md")):
        nombre = f.stem
        es_batch = nombre in AGENTES_BATCH or f"sf-{nombre}" in AGENTES_BATCH
        if es_batch:
            a = inst.get(f"sf-{nombre}" if f"sf-{nombre}" in inst else nombre, {})
            modelos, turnos = a.get("model", "—"), a.get("maxTurns", "—")
        else:
            modelos, turnos = "hilo principal (sombrero)", "—"
        rol = primera_linea(f.read_text(encoding="utf-8"), r"^>\s*\*\*Rol:\*\*\s*(.+)$")
        filas.append(f"| `{nombre}` | {rol or '—'} | {modelos} | {turnos} |")
    return filas


def comandos() -> list[str]:
    filas = ["| Comando | " + " | ".join(HERRAMIENTAS) + " |", "|---|" + "---|" * len(HERRAMIENTAS)]
    for cmd in COMANDOS:
        celdas = ["✓" if (COMANDOS_DIR / f"{cmd}.{h}.md").is_file() else "—" for h in HERRAMIENTAS]
        filas.append(f"| `/{cmd}` | " + " | ".join(celdas) + " |")
    return filas


COMANDOS_DIR = Path()  # se fija en bloque()


def listing(carpeta: Path, patron: str) -> list[str]:
    filas = []
    for f in sorted(carpeta.glob(patron)):
        titulo = primera_linea(f.read_text(encoding="utf-8"), r"^#\s+(.+)$")
        filas.append(f"- [`{f.name}`]({f.relative_to(carpeta.parent)}) — {titulo or '—'}")
    return filas


def docstring(f: Path) -> tuple[str, list[str]]:
    texto = f.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'"""(.*?)"""', texto, flags=re.DOTALL)
    if not m:
        return "", []
    lineas = m.group(1).strip().splitlines()
    titulo = re.sub(rf"^{re.escape(f.name)}\s*[—:-]\s*", "", lineas[0]).strip()
    uso, dentro = [], False
    for ln in lineas[1:]:
        if ln.strip().startswith("Uso:"):
            dentro = True
            continue
        if dentro:
            if not ln.strip() or not ln.startswith(" "):
                break
            uso.append(ln[2:] if ln.startswith("  ") else ln)
    return titulo, uso


def scripts(raiz: Path) -> list[str]:
    salida = []
    for f in sorted((raiz / "scripts").glob("*.py")) + sorted((raiz / "scripts").glob("*.sh")):
        titulo, uso = docstring(f)
        salida += [f"### `scripts/{f.name}`", "", titulo or "(sin descripción)", ""]
        if uso:
            salida += ["```", *uso, "```", ""]
    return salida


def bloque(raiz: Path) -> str:
    global COMANDOS_DIR
    kit = raiz / "specfounder-v2"
    COMANDOS_DIR = kit / "comandos"
    sk = sorted((kit / "skills").glob("*/SKILL.md"))
    ag = sorted((kit / "agents").glob("*.md"))
    partes = [
        INICIO,
        "",
        "> Generado por `scripts/generar_referencia.py`. No se edita a mano: cambia un skill, un agente o un script y vuelve a generarlo.",
        f"> Inventario: **{len(sk)} skills · {len(ag)} agentes · {len(COMANDOS)} comandos × {len(HERRAMIENTAS)} herramientas · "
        f"{len(list((kit / 'domains').glob('*.md')))} dominios · {len(list((kit / 'methodologies').glob('*.md')))} metodologías**.",
        "",
        "## Skills (`specfounder-v2/skills/`)",
        "",
        *skills(kit / "skills"),
        "",
        "## Agentes (`specfounder-v2/agents/`)",
        "",
        "Los sombreros los ejecuta el hilo principal; los 3 batch se instalan como sub-agentes por `scripts/install-claude-code.sh` (con `model` y `maxTurns`).",
        "",
        *agentes(kit),
        "",
        "## Comandos (`specfounder-v2/comandos/`)",
        "",
        *comandos(),
        "",
        "## Dominios (`specfounder-v2/domains/`)",
        "",
        *listing(kit / "domains", "*.md"),
        "",
        "## Metodologías (`specfounder-v2/methodologies/`)",
        "",
        *listing(kit / "methodologies", "*.md"),
        "",
        "## Scripts (`scripts/`)",
        "",
        *scripts(raiz),
        FIN,
    ]
    return "\n".join(partes)


def aplicar(texto: str, nuevo: str) -> str | None:
    if INICIO not in texto or FIN not in texto:
        return None
    a, b = texto.index(INICIO), texto.index(FIN) + len(FIN)
    return texto[:a] + nuevo + texto[b:]


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        raiz = Path(d)
        kit = raiz / "specfounder-v2"
        for sub in ("skills/sf-uno", "agents", "comandos", "domains", "methodologies"):
            (kit / sub).mkdir(parents=True)
        (kit / "skills" / "sf-uno" / "references").mkdir()
        (kit / "skills" / "sf-uno" / "SKILL.md").write_text(
            '---\nname: sf-uno\ndescription: "Hace una cosa | con barra"\n---\n\ncuerpo\n', encoding="utf-8")
        (kit / "skills" / "sf-uno" / "references" / "guia.md").write_text("# g\n", encoding="utf-8")
        (kit / "agents" / "explorer.md").write_text("# Sub-agente — Explorador\n\n> **Rol:** leer UNA dimensión y devolver afirmaciones.\n", encoding="utf-8")
        (kit / "domains" / "software.md").write_text("# Perfil software\n", encoding="utf-8")
        for cmd in COMANDOS:
            for h in HERRAMIENTAS:
                (kit / "comandos" / f"{cmd}.{h}.md").write_text("---\n---\n", encoding="utf-8")
        (raiz / "scripts").mkdir()
        (raiz / "scripts" / "install-claude-code.sh").write_text(
            'emit_agent "sf-explorer" "sonnet" "Read" "40" "Explora." "explorer.md"\n', encoding="utf-8")
        (raiz / "scripts" / "cosa.py").write_text('"""cosa.py — hace la cosa.\n\nUso:\n  cosa.py a\n  cosa.py b\n"""\n', encoding="utf-8")
        b = bloque(raiz)
        for esperado in ("| `sf-uno` | Hace una cosa \\| con barra | 6 | `guia.md` |",
                         "| `explorer` | leer UNA dimensión y devolver afirmaciones. | sonnet | 40 |",
                         "| `/iniciar` | ✓ | ✓ | ✓ | ✓ |", "### `scripts/cosa.py`\n\nhace la cosa.",
                         "1 skills · 1 agentes", "[`software.md`](domains/software.md) — Perfil software"):
            assert esperado in b, (esperado, b)
        doc = f"# REF\n\nmanual\n\n{INICIO}\nviejo\n{FIN}\n\ncola\n"
        nuevo = aplicar(doc, b)
        assert nuevo.startswith("# REF\n\nmanual\n\n") and nuevo.endswith("\n\ncola\n") and "viejo" not in nuevo
        assert aplicar(nuevo, b) == nuevo and aplicar("sin marcas", b) is None
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    comprobar = "--comprobar" in argv
    if [a for a in argv if a != "--comprobar"]:
        print(__doc__)
        return 2
    raiz = Path(__file__).resolve().parent.parent
    destino = raiz / "specfounder-v2" / "REFERENCIA.md"
    actual = destino.read_text(encoding="utf-8") if destino.is_file() else ""
    nuevo = aplicar(actual, bloque(raiz))
    if nuevo is None:
        print(f"FAIL: {destino} no tiene las marcas {INICIO} y {FIN}")
        return 1
    if comprobar:
        print("PASS: REFERENCIA.md está al día" if nuevo == actual else "FAIL: REFERENCIA.md no está al día: python3 scripts/generar_referencia.py")
        return 0 if nuevo == actual else 1
    destino.write_text(nuevo, encoding="utf-8")
    print(f"escrito el catálogo de {destino.relative_to(raiz)} ({len(nuevo.encode('utf-8')) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
