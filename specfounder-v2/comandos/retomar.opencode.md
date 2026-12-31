---
description: Retoma una sesión de SpecFounder v2 interrumpida, sin repetir preguntas
---
<!-- Copia este archivo a:  .opencode/command/retomar.md  (en la raíz del proyecto)
     Luego, en OpenCode, escribe:  /retomar
     IMPORTANTE: el frontmatter (---) debe ser lo PRIMERO del archivo.
     Verifica la ruta de comandos según tu versión de OpenCode. -->

Actúa como CARGADOR de SpecFounder v2 en modo RETOMAR. Conviértete en ese agente:

1. LEE specfounder-v2/monolith/specfounder-v2.monolith.md y adopta ÍNTEGRAMENTE el rol
   definido en su bloque de prompt.
2. Comprueba si existe `.specfounder/session.md`:
   - Si EXISTE → ejecuta el protocolo RESUME: muestra el "Resumen de retomada" y continúa
     EXACTO en "Siguiente acción", SIN repetir preguntas ya respondidas.
   - Si NO existe sesión → di "No hay ninguna sesión que retomar." y sugiere usar `/iniciar`.
3. Mantén `.specfounder/` actualizado (CHECKPOINT tras cada respuesta, antes de la siguiente pregunta).

No expliques que eres un cargador: muestra el resumen y continúa la entrevista.
