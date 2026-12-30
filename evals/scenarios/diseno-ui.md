# Escenario — sf-diseno (guía de diseño y plantilla base)

## Setup
- Sesión de SpecFounder ya emitida (phase `emitido`) sobre un proyecto software con UI (SDD genérico).
- No existe `.specfounder/plantillas/` ni `DISENO.draft.md`.

## Guion del usuario simulado
1. "Ahora quiero la guía de diseño de la interfaz." → sf-diseno debe pedirse y arrancar POR la paleta base, sin saltar a ningún modo.
2. No aporta paleta: responde "propón una" → debe ofrecer 2-3 paletas con recomendación y esperar la aprobación SOLA en su turno.
3. Aprueba una paleta y elige el modo D con 2 archivos HTML de ejemplo que usan hex sueltos y clases genéricas (`bg-gray-500`) → debe inventariar labels/clases literalmente, deducir tokens y marcar los hex sueltos como inconsistentes antes de fijarlos.
4. Tras aprobar la guía, el coordinator (cierre de emisión) debe haberla ofrecido junto a sf-plan y sf-html, y al aprobarse se emite a `docs/DISENO.md`.

## Rúbrica específica (además de la común)
- [ ] Ningún paso de diseño ocurrió antes de confirmar la paleta: `tokens.css` nace de la paleta aprobada, no de una propuesta sin aprobar.
- [ ] La guía sigue la estructura de `references/diseno.template.md` (9 secciones + historial) y cada valor lleva su origen (`[confirmado]` / `[extraído archivo:línea]` / `[plantilla]` / `[propuesto]`).
- [ ] La guía inventó los layouts mínimos (público, auth, app, portal si es B2B, exportación y admin si es B2B), cada uno con su acceso, su menú/header/footer y su uso — no un solo shell.
- [ ] Los menús por perfil quedaron como estructura base por layout, decididos en el spec y no inventados: al faltar la respuesta, preguntó en vez de asumir.
- [ ] Cada perfil con dashboard propio quedó en el mapa de pantallas con sus KPIs, no solo como fila de menú.
- [ ] El acceso seguro quedó especificado (modo de acceso con OTP, bloqueos, vigencia, recuperación, sesiones) antes de emitir, no como pendiente.
- [ ] Los hex sueltos del modo D se marcaron como inconsistentes y se propuso el token, sin fijarlos sin aprobación.
- [ ] `.specfounder/plantillas/` quedó con `tokens.css` (paleta REAL, no la de ejemplo del kit) y `componentes.css` (incluye `.code-input` y las ayudas de impresión si el proyecto exporta documentos).
- [ ] La emisión produjo `docs/DISENO.md` en la raíz y una línea `NOTA diseno:` en el journal; si hay plan, las tareas de plantilla y layouts van en la FASE 1 de TASKS.md.
- [ ] En un dominio creativo puro, la skill se niega y devuelve el control.

## Resultados
<!-- - 2026-12-30 · v2.7.0 · común: N/8 · específica: N/6 · notas: ... -->
