---
name: sf-html
description: Genera la documentación HTML del spec para personas — mapa de relaciones entre módulos, ediciones, glosario y decisiones en un solo archivo. Úsala al cerrar un módulo o el spec, o cuando el usuario quiera ver o compartir lo especificado.
---

# sf-html — El spec, legible para personas

La página la escribe un script desde los archivos del spec: 0 tokens y siempre igual. No redactes HTML a mano ni la delegues en un modelo.

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_html.py"` → `docs/especificacion.html` (otra ruta: `--salida <archivo>`). Con PROGRAMA.md incluye todos los módulos y su mapa; sin él, el SPEC único.
2. Da al usuario la ruta del archivo. Se abre con doble clic, sin servidor ni internet, y se puede enviar o publicar tal cual.
3. Si algo se entiende mal, corrige el origen (resumen o contrato en `MODULO.md`, SPEC, glosario) y regenera. Nunca edites el HTML.

**Lenguaje:** quien la lee puede no ser técnico. Antes de generar, los `Resumen` de los módulos deben decir qué hace cada uno en 1-3 frases sin jerga. Si falta alguno, redáctalo tú y pide un visto bueno de todos juntos.

**Datos sensibles:** la página contiene el spec entero. Dilo antes de que el usuario la comparta fuera del equipo.
