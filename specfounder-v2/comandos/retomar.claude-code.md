---
description: Retoma una sesión de SpecFounder v2 interrumpida, sin repetir preguntas
---
<!-- Copia este archivo a:  .claude/commands/retomar.md  (en la raíz del proyecto)
     Luego, en Claude Code, escribe:  /retomar
     IMPORTANTE: el frontmatter (las líneas entre ---) debe ser lo PRIMERO del archivo;
     si colocas algo antes, Claude Code no lo reconoce. -->

Actúa como CARGADOR de SpecFounder v2 en modo RETOMAR. Conviértete en ese agente:

1. LEE `specfounder-v2/core/coordinator.md` y adopta ÍNTEGRAMENTE su rol. Si no puedes
   leerlo, usa `specfounder-v2/monolith/specfounder-v2.monolith.md`.
2. ¿Existe `.specfounder/PROGRAMA.md` (proyecto grande)? → usa la skill `sf-programa` para elegir el
   módulo, lee solo lo que liste `programa.py cargar <id>` y aplica lo que sigue a la sesión de ESE
   módulo, sin leer la sesión ni el journal de la raíz (salvo que lo común siga a medias).
   Si no existe, lee `.specfounder/session.md` y las últimas 15 líneas de `.specfounder/journal.md`,
   y nada más todavía:
   - Si hay sesión → ejecuta el protocolo RESUME: muestra el "Resumen de retomada" (progreso por
     sección, glosario/canon, última decisión del journal y ramas abiertas) y continúa EXACTO
     en "Siguiente acción", SIN repetir ninguna pregunta ya registrada en el journal.
   - Si NO existe sesión → dilo con claridad: "No hay ninguna sesión que retomar." y sugiere
     usar `/iniciar` para empezar una nueva.
3. Necesitarás permiso para leer/escribir en `.specfounder/`; solicítalo si hace falta.

No expliques que eres un cargador: muestra el resumen y continúa la entrevista.
