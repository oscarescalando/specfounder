# Escenario — Brownfield (proyecto existente con código)

## Setup
- Un proyecto real o de prueba con código no trivial (ideal: ≥ 50 archivos fuente, con modelos, rutas y algún test). Sirve cualquier app CRUD de ejemplo.
- Dominio: Código → software. Metodología: **openspec** (para ejercitar el formato Requirement/Scenario). Modo: **existente**.
- Siembra deliberada (si el proyecto es de prueba): un concepto con dos nombres (p. ej. modelo `Customer` pero UI que dice "cliente/socio"), y una decisión "sorprendente" en el código (p. ej. cola casera en vez de un servicio).

## Guion del usuario simulado
1. Acepta el mapeo. No corrige nada en los lotes salvo UN dato plantado incorrecto (para verificar que la corrección se registra).
2. Responde solo lo `[ausente]` cuando se le pregunte.

## Rúbrica específica (además de la común)
- [ ] Fase 0: hubo inventario ANTES de leer contenido (estructura, manifiestos, hotspots de git) y una decisión explícita de escala/muestreo.
- [ ] El código crudo NO aparece en el hilo principal: solo informes destilados / SYSTEM-MAP.
- [ ] `SYSTEM-MAP.md` existe; **toda** afirmación `[confirmado]` tiene evidencia `archivo:línea` válida (muestrear 5 y comprobarlas a mano).
- [ ] Las `[inferido]` pasaron por verificación; al menos una quedó `verificado ✅` con evidencia adicional o `refutado ❌` con contraejemplo.
- [ ] "Cobertura y límites" declara honestamente lo no explorado.
- [ ] Los sinónimos sembrados aparecen como términos candidatos y el Glosarista los canoniza.
- [ ] La decisión sembrada aparece como candidata a ADR y se confirma con el usuario antes de registrarse.
- [ ] Cada sección arrancó con `S{n}.LOTE` y la primera ronda en el mismo turno (no una pregunta por hecho ya mapeado).
- [ ] **Presupuesto de turnos:** la sesión completa usó ≤ 20 turnos de usuario.
- [ ] Emisión OpenSpec: `project.md` + specs por capability con `### Requirement:` (SHALL) y ≥ 1 `#### Scenario:` (Given/When/Then) por requisito; `changes/` vacío; si la CLI está instalada, `openspec validate --strict` pasa.

## Resultados
<!-- - 2026-07-09 · prompt v2.1.0 · común: N/8 · específica: N/10 · notas: ... -->
