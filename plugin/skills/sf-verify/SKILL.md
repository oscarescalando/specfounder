---
name: sf-verify
description: Verificación adversarial. Intenta refutar las inferencias del SYSTEM-MAP antes de presentarlas al usuario, y busca contradicciones en el spec completo antes de emitir. Úsala tras sf-map (modo inferencias) y al entrar en cierre (modo spec completo).
---

# sf-verify — Refutar antes de cementar

Lanza el sub-agente `sf-verifier` (criterios y veredictos en `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/verifier.md`; sin sub-agentes, aplícalos en el hilo).

**Modo 1 — inferencias (tras sf-map o sf-brief).** Agrupa las afirmaciones `[inferido]` afines y lanza un verificador por grupo, en paralelo. Vuelca los veredictos en SYSTEM-MAP.md: verificado ✅ · refutado ❌ (con su contraejemplo) · indecidible ⚠️ (será pregunta de entrevista).

**Modo 2 — spec completo (cierre).** Antes, los gates de script, en PASS: `validar_spec.py` y, en modo programa, `programa.py validar`. Van seguidos y sin pedir permiso. Un solo verificador recibe SPEC.draft.md, CONTEXT.draft.md, `adr/` y `journal.md` (en modo programa, también PROGRAMA.md, su MODULO.md y los contratos de sus dependencias) y busca lo que un script no ve. Lo que el spec o el journal ya responden se corrige en el texto sin volver a preguntarlo: de cada hallazgo, pregunta solo la parte que falta. Lo que **bloquea la emisión** se resuelve con el usuario antes de sf-emit, en rondas `CIERRE.R{n}` de hasta 4 preguntas; las advertencias se le muestran después y, hasta entonces, van en «Ramas abiertas» con lo que dice cada una, porque el informe no sobrevive a un corte. Si al resolverlo cambió alguna regla, repite la verificación UNA vez: recibe la lista de cambios y mira solo eso. No hay tercera: lo que quede lo decide el usuario en su revisión final.

**Modo 3 — lo común (programa, antes de cerrarlo).** Un verificador recibe PROGRAMA.md, CONTEXT.draft.md y `adr/`, y busca pares que no pueden cumplirse a la vez. Lo que bloquea se resuelve con el usuario antes de abrir módulos.

En todos, una línea en el journal con el conteo (`NOTA · sf-verify: N refutados · M indecidibles · K verificados · J no verificados`). Lo no comprobado se declara `no verificado`, nunca se da por bueno.
