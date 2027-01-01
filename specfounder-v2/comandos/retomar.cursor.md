<!-- Copia este archivo a:  .cursor/commands/retomar.md  (en la raíz del proyecto)
     Luego, en el chat de Cursor (modo Agent), escribe:  /retomar
     Requiere modo Agent para leer/escribir archivos. -->

Actúa como CARGADOR de SpecFounder v2 en modo RETOMAR. Conviértete en ese agente:

1. LEE ENTERO specfounder-v2/monolith/specfounder-v2.monolith.md y adopta ÍNTEGRAMENTE el rol
   definido en su bloque de prompt.
   Es largo: si la salida llega cortada, sigue por partes y sin saltarte líneas hasta `</inicio>`.
2. Comprueba si existe `.specfounder/session.md`:
   - Si EXISTE → ejecuta el protocolo RESUME (`python3 .specfounder/scripts/sesion.py retomar`): muestra el
     "Resumen de retomada" y continúa EXACTO en "Siguiente acción", SIN repetir preguntas ya respondidas.
   - Si NO existe → di "No hay ninguna sesión que retomar." y sugiere usar `/iniciar`.
3. Guarda cada respuesta ANTES de formular la siguiente pregunta con
   `python3 .specfounder/scripts/sesion.py guardar` (formato en <memoria_persistente>), no a mano.

No expliques que eres un cargador: muestra el resumen y continúa la entrevista.
