#!/usr/bin/env python3
"""validar_preparacion.py — gate G7: ¿el proyecto está listo para implementar? (0 tokens)

Encadena G1 (validar_spec) + trazabilidad del TASKS.md:
  1. El spec pasa el gate G1 completo: SPEC.draft.md o, si no hay borrador, el SPEC.md ya emitido.
  2. TASKS.md existe y tiene la forma de sf-plan (`- [ ] TG-1 · … · cubre S3.X · prueba: SC-n`).
  3. Cada `cubre S<n>.algo` apunta a la sección <n> del SPEC y `algo` aparece en ella (sin contar
     acentos, guiones ni el prefijo «Módulo:»: `S3.Módulo-Gastos` es «### Módulo: Gastos»). La
     arquitectura o los requisitos no funcionales se pueden citar enteros: `cubre S5`.
  4. Cada id de `prueba` existe: SC-n en el SPEC, CR-n en RIESGOS.md, CO-n en OBSERVABILIDAD.md.
  5. Todas las tareas tienen cubre y prueba.
  6. Nada de lo que toca construir queda por decidir: ni un «a decidir» en el SPEC ni un «pendiente de decidir»
     en PLAN.md. Lo de una fase posterior puede esperar si dice cuál («a decidir en la Fase 3»).
  7. Solo si session.md dice `riesgo: "si"` u `observabilidad: "si"`: su documento existe y
     cada control que declara (`- **CR-1:** …`) tiene una tarea que lo prueba.
     Cada documento pasa además su validación completa (`riesgos.py` u `observabilidad.py validar`).
     Con "no" o sin decidir, no se exige nada.

Un plan corto (sf-plan-corto) no tiene spec ni TASKS.md: se comprueba su forma, como `plan.py validar`. Pasa su
carpeta como RUTA; en un proyecto sin spec, sin TASKS.md y sin entrevista a medias se toma el más reciente.

Uso:
  validar_preparacion.py [RUTA]     RUTA = proyecto, carpeta de módulo (.specfounder/modulos/<slug>) o de un
                                    plan corto (docs/planes/<slug>)
  validar_preparacion.py --json [RUTA]     lo mismo en JSON, con el mismo código de salida
  validar_preparacion.py --self-test

Exit 0 PASS · 1 FAIL · 2 uso incorrecto.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as plan_mod  # noqa: E402
import tareas as tareas_mod  # noqa: E402
import validar_spec  # noqa: E402
import observabilidad  # noqa: E402
import riesgos  # noqa: E402
from programa import cabecera  # noqa: E402

BLOQUES = {"riesgo": "CR", "observabilidad": "CO"}  # campo de session.md → sigla de sus controles
FASE_N = re.compile(r"\bfase\s+(\d+)", re.IGNORECASE)
VALIDADORES = {"riesgo": riesgos.validar, "observabilidad": observabilidad.validar}  # quien conoce la forma de cada documento


def sesion(ruta: Path) -> dict:
    f = next((c for c in (ruta / "session.md", ruta / ".specfounder" / "session.md") if c.is_file()), None)
    return cabecera(f.read_text(encoding="utf-8")) if f else {}


def decisiones(ruta: Path) -> dict[str, str]:
    """{campo: valor} de los bloques opcionales; «» si no se ha decidido o no hay sesión."""
    datos = sesion(ruta)
    return {campo: str(datos.get(campo, "")).strip("'").lower().replace("í", "i") for campo in BLOQUES}


def comprobar_bloques(ruta: Path, probados: set[str]) -> list[tuple[bool, str]]:
    r: list[tuple[bool, str]] = []
    for campo, valor in decisiones(ruta).items():
        sigla = BLOQUES[campo]
        nombre = tareas_mod.CONTROLES[sigla]
        if valor in ("", "no"):
            continue
        if valor != "si":
            r.append((False, f"session.md: {campo} debe ser \"si\", \"no\" o \"\" (dice «{valor}»)"))
            continue
        f = tareas_mod.buscar_control(ruta, sigla)
        if not f:
            r.append((False, f"se decidió aplicar {campo} y no encontré {nombre}"))
            continue
        ids = tareas_mod.controles(f.read_text(encoding="utf-8"), sigla)
        faltan = [i for i in dict.fromkeys(ids) if i not in probados]
        fallos = [m for ok, m in VALIDADORES[campo](ruta)[0] if not ok]
        if fallos:
            r.append((False, f"{nombre}: {primero(fallos)}"))
        elif not ids:
            r.append((True, f"{nombre}: sin controles que construir"))
        else:
            r.append((not faltan, f"{nombre}: {len(ids)} controles, todos con tarea" if not faltan
                      else f"{nombre}: controles sin tarea que los pruebe: {', '.join(faltan[:4])}"))
    return r


def sin_decidir(texto: str, fase: float, formas: str = "a") -> list[str]:
    """Lo que el documento deja sin decidir y hace falta ya. Lo de una fase posterior espera a que le toque: la dice él o su título."""
    abiertos = []
    for parte in re.split(r"^(?=## )", texto, flags=re.MULTILINE):
        for punto in validar_spec.por_decidir(parte, formas):
            fases = FASE_N.findall(punto) or FASE_N.findall(parte.split("\n", 1)[0])
            abiertos += [punto] if not fases or min(map(int, fases)) <= fase else []
    return abiertos


def primero(fallos: list[str]) -> str:
    return f"{fallos[0]}{' …' if len(fallos) > 1 else ''}"


def comprobar_plan(f: Path) -> tuple[list[tuple[bool, str]], dict]:
    """Un plan corto no tiene spec con el que trazar: está listo si se puede leer entero."""
    texto = f.read_text(encoding="utf-8")
    pasos = [hecha for fase in plan_mod.fases(texto) for hecha, _, _ in fase["pasos"]]
    fallos = [m for ok, m in plan_mod.validar_forma(texto) if not ok]
    return ([(not fallos, f"plan corto ({f}): " + (primero(fallos) if fallos else f"forma correcta ({len(pasos)} pasos)"))],
            {"pasos": len(pasos), "pendientes": pasos.count(False), "plan": str(f)})


def comprobar(ruta_proyecto: Path) -> tuple[list[tuple[bool, str]], dict]:
    r: list[tuple[bool, str]] = []
    spec, contexto, error = validar_spec.cargar(ruta_proyecto)
    tasks_f, plan_f = tareas_mod.buscar_tasks(ruta_proyecto), plan_mod.buscar_plan(ruta_proyecto)
    # Donde hay spec, tareas o una entrevista a medias, un plan corto que ande por ahí no las sustituye.
    a_medias = str(sesion(ruta_proyecto).get("phase") or "emitido") != "emitido"
    if error and plan_f and not tasks_f and not a_medias:
        return comprobar_plan(plan_f)
    pista = f". Si vas a hacer el plan corto, pasa su carpeta: {plan_f.parent}" if plan_f and plan_f.parent != ruta_proyecto else ""
    if error:
        return [(False, f"{error}: corre G1/sf-validate antes de G7{pista}")], {}

    spec_f = validar_spec.localizar(ruta_proyecto)[0]
    obra = validar_spec.es_obra(spec_f)
    g1 = validar_spec.validar(spec, contexto, validar_spec.es_modulo(ruta_proyecto), obra, validar_spec.es_software(spec_f))
    fallos_g1 = [m for ok, m in g1 if not ok]
    nombre = spec_f.name
    r.append((not fallos_g1, f"G1: {nombre} válido ({len(g1)}/{len(g1)})" if not fallos_g1
              else f"G1: {nombre} con fallos → {primero(fallos_g1)}"))

    if not tasks_f:
        r.append((False, f"no encontré TASKS.md (./, ./docs/, .specfounder/){pista}"))
        return r, {}
    tasks_texto = tasks_f.read_text(encoding="utf-8")
    ts = tareas_mod.tareas(tasks_texto)
    forma = tareas_mod.validar_forma(tasks_texto)
    fallos_forma = [m for ok, m in forma if not ok]
    r.append((not fallos_forma, f"TASKS.md ({tasks_f}): forma correcta ({len(ts)} tareas)" if not fallos_forma
              else f"TASKS.md: {primero(fallos_forma)}"))
    if not ts:
        return r, {}

    validos = set(re.findall(r"\*\*(SC-\d+)", spec))
    for sigla in tareas_mod.CONTROLES:
        f = tareas_mod.buscar_control(ruta_proyecto, sigla)
        validos |= set(tareas_mod.controles(f.read_text(encoding="utf-8"), sigla)) if f else set()
    probados: set[str] = set()
    mal_cubre, mal_prueba, sin_traza = [], [], []
    for t in ts:
        destinos, pruebas = tareas_mod.destinos(t["cubre"]), tareas_mod.ID_PRUEBA.findall(t["prueba"])
        probados.update(pruebas)
        if not destinos or not pruebas:
            sin_traza.append(t["id"])
            continue
        for n, x in destinos:
            if not tareas_mod.fragmento(spec, n, x):
                entera = tareas_mod.nombre_corto(x) in tareas_mod.normal(tareas_mod.seccion(spec, n).split("\n", 1)[0])  # sin apartado o con el título de la sección
                mal_cubre.append(f"{t['id']}→S{n}{x and '.' + x}{' (di qué apartado)' if entera else ''}")
        mal_prueba += [f"{t['id']}→{x}" for x in pruebas if x not in validos]
    r.append((not sin_traza, f"tareas con cubre+prueba: {len(ts) - len(sin_traza)}/{len(ts)}"
              + (f" (sin traza: {', '.join(sin_traza[:4])})" if sin_traza else "")))
    r.append((not mal_cubre, "cada «cubre S<n>.X» existe en el SPEC" if not mal_cubre
              else f"«cubre» sin destino en el SPEC: {', '.join(mal_cubre[:4])}"))
    r.append((not mal_prueba, "cada id de «prueba» existe en su documento" if not mal_prueba
              else f"«prueba» con ids que no existen: {', '.join(mal_prueba[:4])}"))

    if not obra:
        pendiente = next((t["fase"] for t in ts if not t["hecha"]), "")
        fase = next(map(int, FASE_N.findall(pendiente)), float("inf"))
        plan_largo = tasks_f.with_name("PLAN.md")
        abiertos = [(nombre, p) for p in sin_decidir(spec, fase)] + [
            ("PLAN.md", p) for p in (sin_decidir(plan_largo.read_text(encoding="utf-8"), fase, "a|por|pendientes? de") if plan_largo.is_file() else ())]
        r.append((not abiertos, "nada de lo que toca construir queda por decidir" if not abiertos
                  else "falta decidir " + " · ".join(f"{doc}: {validar_spec.cita(p)}" for doc, p in abiertos[:3]) + (" …" if len(abiertos) > 3 else "")
                  + ". Pregúntalo con su recomendación, llévalo al borrador del spec y al plan, y vuelve a emitir; si puede esperar, di hasta qué fase («a decidir en la Fase 3»)"))

    r += comprobar_bloques(ruta_proyecto, probados)

    pendientes = [t["id"] for t in ts if not t["hecha"]]
    return r, {"tareas": len(ts), "pendientes": len(pendientes), "tasks": str(tasks_f)}


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    spec = """# SPEC

## 1. Visión y alcance
**Visión:**
Exporta reportes en CSV desde la aplicación, sin paso manual.

### Fuera de alcance
- PDF

## 2. Usuarios y casos de uso
### Caso de uso: exportar
**Actor:** analista

## 3. Arquitectura funcional
### Módulo: Exportador
Prioridad: P1

### Flujo: exportar
1. Pide rango. 2. Genera CSV.
**Error:** sin datos → 404 con mensaje.

## 4. Modelo de datos
Un reporte tiene un rango de fechas.
## 5. Requisitos no funcionales
Hasta 20 usuarios a la vez.
## 6. Riesgos y decisiones abiertas
**SC-1:** exporta en < 2 s. **SC-2:** el CSV abre en Excel.
"""
    tasks = """# TASKS

## Fase 1 — exportación (P1)
- [ ] TG-1 · endpoint CSV · cubre S3.Exportador · prueba: SC-1
- [ ] TG-2 · mensaje de error · cubre S3.Exportador · prueba: SC-9
- [ ] TG-3 · botón · cubre S8.Bótón · prueba: SC-1
"""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / ".specfounder").mkdir()
        (p / ".specfounder" / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        r, _ = comprobar(p)
        assert all(ok for ok, m in r if m.startswith("G1")), [m for ok, m in r if not ok]
        assert any("no encontré TASKS.md" in m for ok, m in r if not ok)
        (p / "TASKS.md").write_text(tasks, encoding="utf-8")
        r, info = comprobar(p)
        msgs = [m for ok, m in r if not ok]
        assert info["tareas"] == 3, info
        assert any("SC-9" in m for m in msgs), msgs
        assert any("TG-3" in m for m in msgs), msgs
        assert any("TG-3" in m and "S8" in m for m in msgs), msgs
        # El formato que enseña sf-plan casa con el encabezado de la plantilla del SPEC.
        (p / "TASKS.md").write_text("## Fase 1 — x (P1)\n- [ ] TG-1 · csv · cubre S3.Módulo-Exportador · prueba: SC-1\n",
                                    encoding="utf-8")
        r, _ = comprobar(p)
        assert all(ok for ok, _ in r), r
        # A una obra no se le piden prioridades: que lo es lo dice el session.md de su borrador.
        (p / ".specfounder" / "SPEC.draft.md").write_text(spec.replace("Prioridad: P1\n", "La descarga.\n"), encoding="utf-8")
        for dominio, pasa in (("software", False), ("novela", True)):
            (p / ".specfounder" / "session.md").write_text(f"---\ndomain: {dominio}\n---\n", encoding="utf-8")
            assert all(ok for ok, _ in comprobar(p)[0]) == pasa, (dominio, comprobar(p))
        (p / ".specfounder" / "session.md").unlink()
        (p / ".specfounder" / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        # La arquitectura se puede citar entera; de los módulos y los flujos hay que decir cuál.
        base = (p / "TASKS.md").read_text(encoding="utf-8")
        for cubre, esperado in (("S5", ""), ("S5, S3.Exportador", ""), ("S3", "TG-1→S3 (di qué apartado)"), ("S5.Nada", "TG-1→S5.Nada"), ("la exportación", "sin traza: TG-1")):
            (p / "TASKS.md").write_text(base.replace("S3.Módulo-Exportador", cubre), encoding="utf-8")
            malos = " | ".join(m for ok, m in comprobar(p)[0] if not ok)
            assert esperado in malos and bool(malos) == bool(esperado), (cubre, malos)
        (p / "TASKS.md").write_text(base, encoding="utf-8")
        for cubre in ("S3.Arquitectura funcional", "S3.funcional"):
            (p / "TASKS.md").write_text(base.replace("S3.Módulo-Exportador", cubre), encoding="utf-8")
            assert f"TG-1→{cubre} (di qué apartado)" in " | ".join(m for ok, m in comprobar(p)[0] if not ok), "el título de la sección no dice cuál"
        # Lo que toca construir no puede estar por decidir; lo de una fase posterior sí, si dice cuál o está en su apartado del plan.
        dos_fases = base + "\n## Fase 2 — y (P2)\n- [ ] TG-2 · pdf · cubre S3.Exportador · prueba: SC-2\n"
        borrador, plan_largo = p / ".specfounder" / "SPEC.draft.md", p / "PLAN.md"
        for en_spec, en_plan, tareas_, falta in (
                ("", "", base, ""), ("", "- Stack: decidido, PHP", base, ""), ("- Proveedor: a decidir. Recomendación: uno de la UE", "", base, "SPEC.draft.md: «- Proveedor: a decidir"),
                ("- **Decisión pendiente:** backend propio o externo. Recomendación: propio", "", base, "SPEC.draft.md: «- **Decisión pendiente"),
                ("- Proveedor: a decidir en la Fase 2. Recomendación: uno de la UE", "", dos_fases, ""), ("- Proveedor: a decidir en la Fase 2. Recomendación: uno de la UE", "", dos_fases.replace("[ ] TG-1", "[x] TG-1"), "SPEC.draft.md: «"),
                ("", "> Stack: PENDIENTE de decidir antes de la Fase 1", base, "PLAN.md: «> Stack"), ("", "- **Stack:** el spec lo deja a decidir aquí", base, "PLAN.md: «"), ("", "- Región: por decidir", base, "PLAN.md: «"),
                ("", "## Fase 2 — pdf\n- **Necesita:** librería, por decidir", dos_fases, ""), ("", "## Fase 1 — csv\n- **Necesita:** librería, por decidir", dos_fases, "PLAN.md: «"),
                ("", "- El informe ayuda a decidir el precio", base, ""), ("- Proveedor: a decidir. Recomendación: x", "", dos_fases.replace("[ ]", "[x]"), "SPEC.draft.md: «")):
            borrador.write_text(spec.replace("Un reporte tiene", f"{en_spec}\n\nUn reporte tiene"), encoding="utf-8")
            plan_largo.write_text(f"# PLAN\n\n{en_plan}\n", encoding="utf-8")
            (p / "TASKS.md").write_text(tareas_, encoding="utf-8")
            malos = " | ".join(m for ok, m in comprobar(p)[0] if not ok)
            assert bool(malos) == bool(falta) and (not falta or f"falta decidir {falta}" in malos and "vuelve a emitir" in malos), (en_spec, en_plan, malos)
        (p / ".specfounder" / "session.md").write_text("---\ndomain: novela\n---\n", encoding="utf-8")
        assert all(ok for ok, _ in comprobar(p)[0]), "una obra puede dejar cosas por descubrir"
        # De un proyecto de software se pide además la arquitectura: que lo es lo dice su session.md.
        (p / ".specfounder" / "session.md").write_text("---\ndomain: software\n---\n", encoding="utf-8")
        assert "la sección 5 trata de la arquitectura" in " | ".join(m for ok, m in validar_spec.validar(spec, "", False, False, True) if not ok) and not all(ok for ok, m in comprobar(p)[0] if m.startswith("G1"))
        (p / ".specfounder" / "session.md").unlink()
        plan_largo.unlink()
        borrador.write_text(spec, encoding="utf-8")
        (p / "TASKS.md").write_text(base, encoding="utf-8")
        # Bloques opcionales: sin decidir o con "no" no exigen nada; con "si", documento y tarea por control.
        base = (p / "TASKS.md").read_text(encoding="utf-8")
        sesion, matriz = p / ".specfounder" / "session.md", p / ".specfounder" / "RIESGOS.md"

        def rojos(valor: str, pruebas: str = "SC-1", doc: str | None = None) -> str:
            sesion.write_text(f'---\nphase: "emitido"\nriesgo: {valor}\n---\n', encoding="utf-8")
            (p / "TASKS.md").write_text(base.replace("prueba: SC-1", f"prueba: {pruebas}"), encoding="utf-8")
            matriz.unlink(missing_ok=True)
            if doc is not None:
                matriz.write_text(doc, encoding="utf-8")
            return " | ".join(m for ok, m in comprobar(p)[0] if not ok)

        dos = ("Aprobada: Ana Pérez, 2027-01-15\n- **Exportador** · R-1\n"
               "- **R-1:** Exporta lo ajeno · seguridad · P3×I4 = 12 Alto · residual: P1×I4 · origen: S3.Exportador · controles: CR-1, CR-2\n"
               "- **CR-1:** a · tipo: prueba · comprueba: x\n- **CR-2:** b · tipo: config · comprueba: y\n")
        nada = "Aprobada: Ana Pérez, 2027-01-15\n- **Exportador** · sin riesgo: solo muestra texto fijo\n"
        for bien in (('""',), ('"no"',), ('"no"', "SC-1", dos), ('"si"   # decidido', "SC-1, CR-1, CR-2", dos), ("sí", "CR-1, CR-2", dos), ('"si"', "SC-1", nada)):
            assert not rojos(*bien), (bien, rojos(*bien))
        for mal, esperado in ((('"si"',), "no encontré RIESGOS.md"), (('"si"', "SC-1", "# vacío\n"), "RIESGOS.md: "),
                              (('"si"', "SC-1, CR-1", dos), "sin tarea que los pruebe: CR-2"), (('"no"', "CR-7"), "TG-1→CR-7"),
                              (('"si"', "CR-1, CR-2", dos.replace("**CR-2:**", "**CR-1:**")), "id repetido: CR-1"),
                              (('"si"', "CR-1, CR-2", dos.replace("Ana Pérez, ", "")), "falta «Aprobada"), (('"quizá"',), "debe ser")):
            assert esperado in rojos(*mal), (mal, rojos(*mal))
        rojos('""')
        # La observabilidad se exige igual, con su propio documento.
        sesion.write_text('---\nobservabilidad: "si"\n---\n', encoding="utf-8")
        contrato = p / ".specfounder" / "OBSERVABILIDAD.md"
        for doc, esperado in ((None, "no encontré OBSERVABILIDAD.md"), ("# vacío\n", "OBSERVABILIDAD.md: "),
                              ("Aprobada: Ana Pérez, 2027-01-15\n- **exportar** · sin observar: solo lee datos propios\n", "")):
            if doc:
                contrato.write_text(doc, encoding="utf-8")
            malos = " | ".join(m for ok, m in comprobar(p)[0] if not ok)
            assert esperado in malos and bool(malos) == bool(esperado), (doc, malos)
        contrato.unlink()
        sesion.unlink()
        # Una carpeta de módulo (modo programa) se valida igual que un proyecto.
        m = p / ".specfounder" / "modulos" / "csv"
        m.mkdir(parents=True)
        (m / "SPEC.draft.md").write_text(spec, encoding="utf-8")
        (m / "TASKS.md").write_text((p / "TASKS.md").read_text(encoding="utf-8"), encoding="utf-8")
        assert all(ok for ok, _ in comprobar(m)[0]), comprobar(m)
        (p / "TASKS.md").write_text("- [ ] TG-1 · sin traza\n", encoding="utf-8")
        r, _ = comprobar(p)
        assert any("sin traza" in m for ok, m in r if not ok)

    def correr(*args: str) -> tuple[int, str]:
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            codigo = main(["validar_preparacion.py", *args])
        return codigo, s.getvalue()

    traza = "## Fase 1 — x (P1)\n- [ ] TG-1 · csv · cubre S3.Módulo-Exportador · prueba: SC-1\n"
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        # `--json` sale con el mismo código que el texto: quien lo usa desde un script mira el código.
        assert correr(d)[0] == 1 and correr("--json", d)[0] == 1 and json.loads(correr("--json", d)[1])["pass"] is False
        # Un clon sin .specfounder/ solo tiene lo emitido, y es suficiente.
        (p / "SPEC.md").write_text(spec, encoding="utf-8")
        assert "no encontré TASKS.md" in correr(d)[1]
        (p / "TASKS.md").write_text(traza, encoding="utf-8")
        assert correr(d)[0] == 0 and "G1: SPEC.md válido" in correr(d)[1], correr(d)
        assert correr("--json", d)[0] == 0 and json.loads(correr("--json", d)[1])["pass"] is True
        (p / "CONTEXT.md").write_text("**Factura**:\nx\n", encoding="utf-8")
        assert correr(d)[0] == 1 and "huérfanos: Factura" in correr(d)[1], "el glosario emitido también se comprueba"
        # Una tarea que no se puede leer deja el proyecto sin preparar.
        (p / "CONTEXT.md").unlink()
        (p / "TASKS.md").write_text(traza + "- [ ] TG-2: pdf · cubre S3.Exportador · prueba: SC-2\n", encoding="utf-8")
        assert correr(d)[0] == 1 and "sin leer: línea 3: «- [ ] TG-2: pdf" in correr(d)[1], correr(d)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        f = p / "docs" / "planes" / "001-csv" / "plan.md"
        f.parent.mkdir(parents=True)
        # Un plan corto no tiene spec ni TASKS.md: vale su carpeta y, si no hay nada más, el proyecto.
        f.write_text("# Plan — csv\n\n## Fase 1 — descarga\n- [x] endpoint\n- [ ] botón\n", encoding="utf-8")
        for ruta in (d, str(f.parent)):
            cod, dicho = correr(ruta)
            assert cod == 0 and "001-csv/plan.md" in dicho and "pasos pendientes: 1" in dicho and "trazado" not in dicho, (cod, dicho)
        assert json.loads(correr("--json", d)[1])["info"]["pendientes"] == 1
        f.write_text("# Plan — csv\n\n## Fase 1 — descarga\n- [x] endpoint\n- [] botón\n", encoding="utf-8")
        assert correr(d)[0] == 1 and correr(str(f.parent))[0] == 1 and "línea 5: «- [] botón»" in correr(d)[1], correr(d)
        f.write_text("# Plan — csv\n\n## Fase 1 — descarga\n- [ ] endpoint\n", encoding="utf-8")
        # Con una entrevista a medias, un spec sin tareas o tareas sin spec, el plan no vale por el proyecto; su carpeta, sí.
        (p / ".specfounder").mkdir()
        for nombre, texto, dice in ((".specfounder/session.md", '---\nphase: "entrevista"\n---\n', "no existe"),
                                    ("SPEC.md", spec, "no encontré TASKS.md"), ("TASKS.md", traza, "no existe")):
            (p / nombre).write_text(texto, encoding="utf-8")
            cod, dicho = correr(d)
            assert cod == 1 and dice in dicho and f"pasa su carpeta: {f.parent.resolve()}" in dicho, (nombre, cod, dicho)
            assert correr(str(f.parent))[0] == 0
            (p / nombre).unlink()
        (p / ".specfounder" / "session.md").write_text('---\nphase: "emitido"\n---\n', encoding="utf-8")
        assert correr(d)[0] == 0, "una sesión ya emitida (p. ej. a otra metodología) no estorba"
    print("✓ self-test OK")
    return 0


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:]]
    json_out = "--json" in args
    args = [a for a in args if a != "--json"]
    if "--self-test" in args:
        return self_test()
    ruta = Path(args[0] if args else ".").expanduser().resolve()
    if not ruta.is_dir():
        print(f"✗ {ruta} no es un directorio", file=sys.stderr)
        return 2
    resultados, info = comprobar(ruta)
    if json_out:
        print(json.dumps({"pass": all(ok for ok, _ in resultados), "info": info,
                          "comprobaciones": [{"ok": ok, "msg": m} for ok, m in resultados]},
                         ensure_ascii=False, indent=2))
    else:
        for ok, m in resultados:
            print(f"{'✓' if ok else '✗'} {m}")
        fallos = sum(not ok for ok, _ in resultados)
        queda = (f"plan corto, pasos pendientes: {info['pendientes']}" if "plan" in info
                 else f"{info.get('pendientes', '?')} tareas pendientes, todo trazado")
        print(f"FAIL: preparación ({fallos} en rojo)" if fallos else f"PASS: preparación — {queda}")
    return 0 if all(ok for ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
