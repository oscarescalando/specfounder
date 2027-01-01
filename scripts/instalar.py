#!/usr/bin/env python3
"""instalar.py — instalador genérico de SpecFounder para hosts que NO son Claude Code, fail-closed.

Qué instala lo decide `superficies.py` (la tabla de superficies), no este script: si el host
no declara una capacidad, no se instala y la degradación se anuncia en voz alta.

Modo por defecto = PUNTERO (0 tokens siempre-on): la regla del host no incrusta el monolito,
sino que ordena LEERLO cuando se pida trabajo de spec. Con `--siempre` se incrusta completo
(el peso cuenta contra el presupuesto siempre-on del host, y se avisa si se pasa).

Uso:
  instalar.py <ide> <proyecto> [--siempre]     ide: opencode | codex | cursor | antigravity
  instalar.py <ide> <proyecto> --actualizar    sustituye un kit de una versión anterior
  instalar.py <ide> --comprobar <proyecto>     ¿lo instalado sigue al día con el monolito canónico?
  instalar.py --self-test

Instala, según declare la superficie del host:
  - kit mínimo (specfounder-v2/monolith + persistence + AYUDA.md): SIEMPRE — el puntero de la regla lo necesita
  - gates (.specfounder/scripts/*.py + rutas-sensibles.conf): SIEMPRE, en cualquier host — son python3 plano
  - comandos (iniciar/retomar/ayuda): solo si el host los declara (codex: globales ~/.codex/prompts)
  - regla (AGENTS.md / .cursor/rules/*.mdc): puntero al monolito, o monolito incrustado con --siempre
Para Claude Code usa scripts/install-claude-code.sh (es el host completo: agentes, skills, hooks).

Exit 0 bien · 1 FAIL (comprobar) · 2 uso incorrecto.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import clasificar_riesgo  # noqa: E402
import superficies  # noqa: E402
import validar_kit  # noqa: E402

COMANDOS = ("iniciar", "retomar", "ayuda")
GATES = ("validar_spec.py", "validar_preparacion.py", "riesgos.py", "observabilidad.py", "tareas.py", "plan.py",
         "clasificar_riesgo.py", "tablero.py", "medir_sesiones.py", "capacidad.py",
         "programa.py", "sesion.py", "spec_html.py")
CONF = "rutas-sensibles.conf"
KIT_MINIMO = ("monolith", "persistence")  # lo que la regla-puntero y el monolito necesitan en el destino
INI = "<!-- specfounder:inicio -->"
FIN = "<!-- specfounder:fin -->"

PUNTERO_AGENTS = """# SpecFounder v2 (modo SDD)

Cuando se pida crear o retomar el spec de este proyecto, LEE ENTERO primero
`specfounder-v2/monolith/specfounder-v2.monolith.md` de este repositorio y adopta
ÍNTEGRAMENTE el rol definido en su bloque de prompt. No resumas el monolito: trabaja según él.
Es largo: si la salida llega cortada, sigue por partes y sin saltarte líneas hasta `</inicio>`.
El estado de sesión vive en `.specfounder/` (session.md = cursor, journal.md = histórico) y se
guarda tras cada respuesta con `python3 .specfounder/scripts/sesion.py guardar`."""


def bloque_canonico() -> str:
    mono = (RAIZ / "specfounder-v2" / "monolith" / "specfounder-v2.monolith.md").read_text(encoding="utf-8")
    return validar_kit.bloque_monolito(mono)


def instalar_kit(proyecto: Path, actualizar: bool = False) -> list[str]:
    """Vende el kit mínimo al destino. Si el monolito del destino difiere del canónico, avisa y no toca
    nada salvo con `actualizar`. Si coincide, solo completa los archivos que falten."""
    avisos: list[str] = []
    canon = bloque_canonico()
    destino_mono = proyecto / "specfounder-v2" / "monolith" / "specfounder-v2.monolith.md"
    difiere = destino_mono.is_file() and validar_kit.bloque_monolito(destino_mono.read_text(encoding="utf-8")) != canon
    if difiere and not actualizar:
        return ["⚠ el kit del proyecto (specfounder-v2/) es de otra versión o está modificado: NO se ha tocado."
                " Repite con --actualizar para sustituirlo"]
    for pieza in KIT_MINIMO:
        src, dst = RAIZ / "specfounder-v2" / pieza, proyecto / "specfounder-v2" / pieza
        for f in src.rglob("*"):
            d = dst / f.relative_to(src)
            if f.is_file() and (actualizar or not d.exists()):
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, d)
    ayuda = proyecto / "specfounder-v2" / "AYUDA.md"
    if actualizar or not ayuda.exists():
        shutil.copy(RAIZ / "AYUDA.md", ayuda)
    return avisos


def instalar_gates(proyecto: Path) -> Path:
    destino = proyecto / ".specfounder" / "scripts"
    destino.mkdir(parents=True, exist_ok=True)
    for s in GATES:
        shutil.copy(RAIZ / "scripts" / s, destino / s)
    if (destino / CONF).is_file():  # se renueva entero: lo que el proyecto añadió a su copia pasa antes a .specfounder/
        clasificar_riesgo.main(["", "--conservar", str(destino / CONF), str(proyecto)])
    shutil.copy(RAIZ / "scripts" / CONF, destino / CONF)
    return destino


def instalar_comandos(ide: str, proyecto: Path) -> str | None:
    cfg = superficies.SUPERFICIES[ide]["comandos"]
    if not cfg:
        return None
    destino = Path(cfg["dir"]).expanduser()
    if cfg["en_proyecto"]:
        destino = proyecto / cfg["dir"]
    destino.mkdir(parents=True, exist_ok=True)
    # codex CLI: ~/.codex/prompts/<cmd>.md · VSCode+Copilot: .github/prompts/<cmd>.prompt.md (se avisa aparte)
    for cmd in COMANDOS:
        shutil.copy(RAIZ / "specfounder-v2" / "comandos" / f"{cmd}.{ide}.md", destino / f"{cmd}.md")
    return destino


def bloque_regla(ide: str, siempre: bool) -> str:
    if siempre:
        return f"{INI}\n# SpecFounder v2 (modo SDD)\n\n{bloque_canonico()}\n{FIN}"
    extra = "\n(Referencia la regla con @specfounder-v2 si quieres invocarla a mano.)" if ide == "cursor" else ""
    return f"{INI}\n{PUNTERO_AGENTS}{extra}\n{FIN}"


def instalar_regla(ide: str, proyecto: Path, siempre: bool) -> tuple[Path, str]:
    ruta_regla = superficies.SUPERFICIES[ide]["regla"]
    if not ruta_regla:
        return Path(), ""
    f = proyecto / ruta_regla
    f.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = bloque_regla(ide, siempre)
    actual = f.read_text(encoding="utf-8") if f.is_file() else ""
    if INI in actual and FIN in actual:
        nuevo = actual.split(INI)[0] + cuerpo + actual.split(FIN, 1)[1]
    elif actual.strip():
        nuevo = actual.rstrip() + "\n\n" + cuerpo + "\n"
    else:
        nuevo = cuerpo + "\n"
    f.write_text(nuevo, encoding="utf-8")
    return f, ("incrustado (--siempre)" if siempre else "puntero, 0 tokens siempre-on")


def comprobar(ide: str, proyecto: Path) -> list[tuple[bool, str]]:
    r: list[tuple[bool, str]] = []
    canon = bloque_canonico()

    # kit mínimo vendido: el monolito del destino debe coincidir con el canónico (drift check)
    mono_destino = proyecto / "specfounder-v2" / "monolith" / "specfounder-v2.monolith.md"
    r.append((mono_destino.is_file() and validar_kit.bloque_monolito(mono_destino.read_text(encoding="utf-8")) == canon,
              "specfounder-v2/monolith del proyecto coincide con el canónico (drift check)"))

    ruta_regla = superficies.SUPERFICIES[ide]["regla"]
    f = proyecto / ruta_regla if ruta_regla else None
    if not (f and f.is_file()):
        r.append((False, f"regla ({ruta_regla}): no existe"))
    elif INI not in f.read_text(encoding="utf-8"):
        r.append((False, f"regla ({ruta_regla}): existe pero sin el bloque {INI}"))
    else:
        bloque = f.read_text(encoding="utf-8").split(INI)[1].split(FIN)[0]
        if bloque_canonico() in bloque:
            r.append((True, f"regla ({ruta_regla}): modo --siempre y el bloque coincide con el canónico"))
        elif PUNTERO_AGENTS.strip() in bloque.strip():
            r.append((True, f"regla ({ruta_regla}): modo puntero (nada incrustado que derivar)"))
        else:
            r.append((False, f"regla ({ruta_regla}): el bloque no es ni el puntero ni el monolito canónico"))

    gates = proyecto / ".specfounder" / "scripts"
    faltan = [s for s in (*GATES, CONF) if not (gates / s).is_file()]
    r.append((not faltan, f"gates en .specfounder/scripts/ al día (faltan: {', '.join(faltan) or 'ninguno'})"))
    return r


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        # codex instala comandos globales: el test los redirige al proyecto temporal (NUNCA al home real)
        global_real = superficies.SUPERFICIES["codex"]["comandos"]
        superficies.SUPERFICIES["codex"]["comandos"] = {"dir": str(p / "codex-prompts"), "en_proyecto": False}
        try:
            for ide in ("codex", "cursor", "opencode", "antigravity"):
                assert main(["instalar.py", ide, str(p)]) == 0, ide
                assert (p / ".specfounder" / "scripts" / "tareas.py").is_file()
                assert (p / "specfounder-v2" / "monolith" / "specfounder-v2.monolith.md").is_file()
                r = comprobar(ide, p)
                assert all(ok for ok, _ in r), (ide, [m for ok, m in r if not ok])
            # idempotencia: segunda pasada no duplica el bloque
            regla = p / "AGENTS.md"
            n1 = len(regla.read_text(encoding="utf-8").split(INI))
            main(["instalar.py", "codex", str(p)])
            n2 = len(regla.read_text(encoding="utf-8").split(INI))
            assert n1 == n2 == 2, (n1, n2)
            # preexistente se respeta
            with tempfile.TemporaryDirectory() as d2:
                q = Path(d2)
                (q / "AGENTS.md").write_text("# Mi proyecto\n\nReglas mías.\n", encoding="utf-8")
                main(["instalar.py", "codex", str(q)])
                t = (q / "AGENTS.md").read_text(encoding="utf-8")
                assert t.startswith("# Mi proyecto") and INI in t and "Reglas mías." in t
            # --siempre incrusta el monolito y comprobar lo valida
            with tempfile.TemporaryDirectory() as d3:
                q = Path(d3)
                main(["instalar.py", "cursor", str(q), "--siempre"])
                mdc = q / ".cursor" / "rules" / "specfounder-v2.mdc"
                assert bloque_canonico() in mdc.read_text(encoding="utf-8")
                assert all(ok for ok, _ in comprobar("cursor", q))
            # drift: monolito del destino modificado → comprobar lo detecta
            with tempfile.TemporaryDirectory() as d4:
                q = Path(d4)
                main(["instalar.py", "codex", str(q)])
                m = q / "specfounder-v2" / "monolith" / "specfounder-v2.monolith.md"
                t = m.read_text(encoding="utf-8")
                m.write_text(t.replace("\n```\n", "\n```\nlinea trampa\n", 1), encoding="utf-8")
                fallos = [m2 for ok, m2 in comprobar("codex", q) if not ok]
                assert any("coincide con el canónico" in x for x in fallos), fallos
                # reinstalar no pisa sin permiso; --actualizar sí, y completa lo que falte
                (q / "specfounder-v2" / "AYUDA.md").unlink()
                main(["instalar.py", "codex", str(q)])
                assert "linea trampa" in m.read_text(encoding="utf-8")
                main(["instalar.py", "codex", str(q), "--actualizar"])
                assert "linea trampa" not in m.read_text(encoding="utf-8")
                assert (q / "specfounder-v2" / "AYUDA.md").is_file()
                assert all(ok for ok, _ in comprobar("codex", q))
            # claude-code se delega al instalador dedicado
            out = subprocess.run([sys.executable, __file__, "claude-code", str(p)], capture_output=True, text=True)
            assert "install-claude-code.sh" in out.stdout, out.stdout
            # IDE desconocido → exit 2 (fail-closed)
            assert main(["instalar.py", "windsurf", str(p)]) == 2
        finally:
            superficies.SUPERFICIES["codex"]["comandos"] = global_real
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:]]
    if "--self-test" in args:
        return self_test()
    siempre = "--siempre" in args
    actualizar = "--actualizar" in args
    comprobar_mode = "--comprobar" in args
    args = [a for a in args if a not in ("--siempre", "--comprobar", "--actualizar")]
    if len(args) < 2:
        print(__doc__)
        return 2
    ide, proyecto = args[0], Path(args[1]).expanduser().resolve()
    if ide not in superficies.SUPERFICIES:
        print(f"✗ IDE desconocido: {ide} (conocidos: {', '.join(superficies.SUPERFICIES)})", file=sys.stderr)
        return 2
    if ide == "claude-code":
        print(f"No se ha instalado ni actualizado nada. Claude Code usa el instalador completo: {RAIZ / 'scripts' / 'install-claude-code.sh'} {proyecto}")
        return 0
    if not proyecto.is_dir():
        print(f"✗ {proyecto} no existe", file=sys.stderr)
        return 2
    h = superficies.SUPERFICIES[ide]
    if comprobar_mode:
        resultados = comprobar(ide, proyecto)
        fallos = [m for ok, m in resultados if not ok]
        for m in fallos:
            print(f"✗ {m}")
        print(f"FAIL: {ide} ({len(fallos)} en rojo)" if fallos else f"PASS: {ide} al día")
        return 1 if fallos else 0

    print(f"Instalando SpecFounder en {ide} → {proyecto} (según superficie declarada, fail-closed)")
    avisos = instalar_kit(proyecto, actualizar)
    if not avisos:
        print("  ✓ Kit mínimo → specfounder-v2/ (monolith + persistence + AYUDA.md)")
    for a in avisos:
        print(f"  {a}")
    g = instalar_gates(proyecto)
    print(f"  ✓ Gates deterministas → {g.relative_to(proyecto)}/ ({len(GATES)} scripts + conf, con --self-test)")
    c = instalar_comandos(ide, proyecto)
    if c:
        print(f"  ✓ Comandos iniciar/retomar/ayuda → {c}/")
        if ide == "codex":
            print("    · VSCode+Copilot: los mismos van en .github/prompts/ con sufijo .prompt.md")
    else:
        print("  ↷ este host no declara comandos: pide «Crea el spec…» sin /iniciar")
    f, modo = instalar_regla(ide, proyecto, siempre)
    if modo:
        peso = len(f.read_text(encoding="utf-8").encode()) / 1024 if f.is_file() else 0
        print(f"  ✓ Regla SpecFounder → {f.relative_to(proyecto)} ({modo}; bloque {peso:.1f} KB)")
        if peso > h["presupuesto_kb"] + 2:
            print(f"    ⚠ el bloque pesa {peso:.1f} KB y el presupuesto siempre-on de {ide} es {h['presupuesto_kb']} KB:"
                  " considera el modo puntero (sin --siempre)")
    else:
        print("  ↷ este host no declara regla siempre-on")
    print("  Degradaciones respecto a Claude Code:")
    for x in superficies.degradaciones(ide):
        print(f"    - {x}")
    print(f"✅ Listo. {h['nota']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
