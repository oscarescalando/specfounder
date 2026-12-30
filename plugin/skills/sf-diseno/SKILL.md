---
name: sf-diseno
description: Crea la guía de diseño de vistas/UI (tokens, layout, componentes, mapa de pantallas) y la plantilla base de estilos: paso a paso, copiar de un diseño existente, desde plantilla o extrayendo de ejemplos. Exige primero una paleta de colores. Úsala cuando falte el spec de diseño de la interfaz.
---

# sf-diseno — Guía de diseño y plantilla base de interfaz

SpecFounder especifica QUÉ hace el sistema; esta skill, OPCIONAL, añade CÓMO se ve y se navega: la guía de diseño y la plantilla base de estilos del proyecto. Se invoca aparte de la entrevista y deja sus artefactos en `.specfounder/` para que el SPEC los cite. La guía es neutra al framework; solo la plantilla base asume uno (Tailwind por defecto).

## Pasos (en orden)
1. **Paleta base (prerrequisito de todo).** Si `.specfounder/plantillas/tokens.css` no existe, pide UNA plantilla base de colores: hex sueltos, un proyecto del que copiarla, o "propón una" (entonces ofrece 2-3 paletas con lógica de marca y tu recomendación; la elección se aprueba sola en su turno). Con la paleta confirmada, crea `tokens.css` con el bloque `@theme` (formato en [plantilla-tailwind.md](references/plantilla-tailwind.md)). NADA se diseña sin este archivo.
2. **Elige el modo (uno por turno, con tu recomendación):**
   - **A · Paso a paso** — entrevista corta por capas: principios → tokens restantes (tipografía, radios, sombras, superficies claro/oscuro) → layout (wireframe ASCII) → componentes → mapa de pantallas. Una capa por turno, mostrando lo ya fijado y lo que falta.
   - **B · Copiar de un diseño existente** — el usuario señala un proyecto/repo/sistema de referencia: extrae tokens, clases y patrones con evidencia `archivo:línea` y los normaliza a la guía. Cada valor extraído se muestra y se aprueba; nunca se copia a ciegas.
   - **C · Plantilla base** — parte de las del kit: [tokens-tailwind.css](references/tokens-tailwind.css), [componentes-tailwind.css](references/componentes-tailwind.css) y [componentes.html](references/componentes.html); si `.specfounder/plantillas/` ya tiene versiones del proyecto, esas ganan. Solo se cambia lo que la paleta y el usuario pidan.
   - **D · Extraer de archivos de ejemplo** — el usuario aporta pantallas o componentes existentes (HTML, Blade, JSX…): inventaría LITERALMENTE lo que ya hay (labels, columnas, KPIs, clases usadas), deduce los tokens reales y los fija como "ya existe", marcando lo inconsistente para decidir.
3. **Consolida la guía** en `.specfounder/DISENO.draft.md` con la estructura de [diseno.template.md](references/diseno.template.md): principios, tokens (tabla Token·Valor·Uso), layout, componentes (tabla Componente·Uso·Props), mapa de pantallas (Pantalla·Ruta·Roles·Estado), flujos (Mermaid) e historial versionado.
4. **Cierra la plantilla del proyecto:** `tokens.css` con la paleta REAL (no la de ejemplo del kit) y `componentes.css` en `.specfounder/plantillas/`. Si el proyecto no usa Tailwind, adapta ([plantilla-tailwind.md](references/plantilla-tailwind.md) tiene las variantes v3, CSS plano y otro framework); la guía no cambia.
5. **Cierre y emisión:** checkpoint con NOTA `diseno: <modo> <estado>` en el journal (sf-checkpoint). Cuando el usuario apruebe la guía, se emite a `docs/DISENO.md` en la raíz del proyecto —junto al resto del spec— y queda versionada: cada cambio observable de la interfaz actualiza su historial.

## Salida
- `.specfounder/plantillas/tokens.css` + `.specfounder/plantillas/componentes.css` (+ `componentes.html` local si el modo fue C).
- `.specfounder/DISENO.draft.md`; al aprobarse: `docs/DISENO.md` en la raíz.
- Una línea en el journal: `NOTA diseno: <modo> <estado>`.

## Paradas
- Sin paleta base confirmada no se avanza a ningún modo: es el prerrequisito de los cuatro.
- El proyecto de referencia del modo B no existe o no se puede leer → es un hallazgo, no un error: dilo y pide otra fuente.
- Un valor extraído contradice la paleta confirmada (colores fuera de tokens, hex sueltos) → detente y resuélvelo antes de fijarlo en la guía.
- Dominio creativo puro (novela, serie de imágenes): su guía de estilo vive en el perfil de sf-domain, no aquí. Dilo y devuelve el control.
