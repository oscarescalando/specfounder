---
name: sf-crear-regla
description: Destila una convención aprendida en UNA regla del proyecto destino y la instala donde cada IDE la lee (CLAUDE.md/AGENTS.md, .cursor/rules, .cursorrules). Úsala cuando sf-retro o una revisión detecta un patrón que debe valer siempre, no solo esta vez.
---

# sf-crear-regla — Una convención, una frase, todos los IDEs

Las reglas del proyecto son el aprendizaje barato: una frase que evita repetir un error caro. Si necesita más de dos frases, no es una regla — es una skill o un ADR, y este carril no es el sitio.

## Forma de una regla
Un comportamiento verificable en 1-2 frases + su porqué en una línea. Bien: *"Toda migración incluye su down() — las reversas a mano han costado incidencias."* Mal: *"Cuidado con las migraciones."* (no verificable). Mal: media página de estilo de código (eso vive en el formateador, no en una regla).

## Pasos (en orden)
1. **Deduplica:** busca en los archivos de reglas del proyecto una regla equivalente. Existe → la **actualizas** en vez de añadir (una convención, un solo lugar).
2. **Destina:** pregunta UNA vez dónde (o deduce de lo que el proyecto ya usa): CLAUDE.md/AGENTS.md (hilo principal), `.cursor/rules/`, `.cursorrules`. Escribe el **mismo texto** en todos los elegidos — la regla no puede divergir entre IDEs.
3. **Instala:** añádela bajo una sección existente de reglas/convencciones (no crees una sección nueva por regla). El texto no menciona cómo se aprendió: la regla manda, la historia vive en el journal.
4. **Registro:** journal NOTA `regla: <texto>` para que la próxima retro la vea.

## Salida
La regla (texto exacto) + los archivos donde quedó. Si la persona pidió ver alternativas de redacción, dos versiones máximo — no un taller.

## Paradas
- La "regla" necesita ejemplos largos, excepciones o tablas → proponle ser skill o ADR y para.
- El proyecto no tiene ningún archivo de reglas y no responde dónde → propón CLAUDE.md/AGENTS.md como default (lo leen casi todos los agentes) y crea la sección base.
