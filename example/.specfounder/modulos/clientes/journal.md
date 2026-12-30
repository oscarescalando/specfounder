# Journal — Facturador · Clientes
<!-- SOLO-APPEND: añade líneas al final; NUNCA edites, reordenes ni borres las existentes.
     Formato de línea:  - <timestamp ISO> · <PREFIJO> · <resumen en una línea>
     Prefijos:
       SEL          selección inicial (dominio, metodología, modo, decisión de versionado de .specfounder/)
       SOL          solicitud registrada o aprobada (sf-solicitud)
       MAP          resultado de exploración/mapeo (sf-map)
       S{n}.Q{m} ✅/❌  decisión de entrevista (recomendación aceptada/rechazada)
       S{n}.R{m}    ronda de entrevista: hasta 4 preguntas con sus respuestas
       S{n}.LOTE    confirmación por lotes + primera ronda (modos existente y programa)
       CANON        término canonizado o contradicción resuelta
       ADR-NNNN     decisión irreversible registrada
       EMIT         artefactos emitidos y sus rutas
       CORTE        cierre de sesión por fase, con la siguiente acción
       NOTA         nota libre de retomada
-->

- 2026-12-30T15:25:11Z · SEL · módulo clientes abierto (hereda del programa)
- 2026-12-30T15:25:11Z · NOTA · el usuario elige clientes antes que registro (el recomendado) y usuarios (dependencia aún sin especificar); se sigue con lo que PROGRAMA.md ya fija sobre perfiles
- 2026-12-30T15:25:11Z · NOTA · S1.LOTE y S1.R1 presentados, pendientes de respuesta
- 2026-12-30T15:26:03Z · S1.LOTE ✅ · confirmado sin correcciones
- 2026-12-30T15:26:03Z · S1.R1 ✅ · Qa1 la ficha enseña también sus facturas y lo que debe, solo para consultar · Qa2 se vende sin datos con «Consumidor final» · Q4 acepta los 3 criterios (SC-1 a SC-3) · Q5 fuera: seguimiento de ventas, puntos y promociones masivas
- 2026-12-30T15:26:03Z · CANON · «Consumidor final» añadido al glosario
- 2026-12-30T15:26:03Z · NOTA · el usuario pide: (a) borrar un Cliente, solo el Dueño, el Administrador no ("ya me pasó una vez"); (b) si un Cliente pide borrar sus datos, se borran en todas las partes del sistema, menos lo que obligue la ley
- 2026-12-30T15:26:03Z · NOTA · (a) contradice el perfil Administrador de PROGRAMA.md («Todo, menos el plan»), que tampoco recoge las acciones solo del Dueño de empresas; (b) obliga a otros módulos: política nueva T-16, que choca con T-12 (registro no modificable) y ha de encajar con T-10 y T-14. PROGRAMA.md sin tocar hasta el sí (sf-programa, C). Alcance: solo empresas está empezado y no le afecta
- 2026-12-30T15:26:03Z · NOTA · S2.R1 presentada (Qa1 a Qa3), pendiente de respuesta
- 2026-12-30T15:26:54Z · S2.R1 ✅ · "Sí a las tres" · Qa1 borrar Clientes, solo el Dueño; el Administrador los archiva y recupera · Qa2 regla común T-16 aprobada, con excepción en el registro y 30 días en copias · Qa3 no se borra un Cliente que debe dinero; mientras, se archiva
- 2026-12-30T15:26:54Z · CANON · PROGRAMA.md corregido: perfil Administrador, T-12, T-14 y T-16
- 2026-12-30T15:26:54Z · NOTA · S2.LOTE y S2.R2 presentados, pendientes de respuesta
- 2026-12-30T15:36:27Z · S2.LOTE ✅ · confirmado sin correcciones
- 2026-12-30T15:36:27Z · S2.R2 ✅ · Qa4 Vendedor y Cajero crean Clientes y corrigen sus datos · Qa5 el Vendedor ve todos los Clientes · Qa6 el Cajero ve cuánto debe un Cliente; el Vendedor, solo si debe o no, sin la cifra (cambia la recomendación)
- 2026-12-30T15:36:27Z · CANON · PROGRAMA.md: filas Vendedor y Cajero. Matiza S1.Qa1: lo que enseña la ficha depende del perfil
- 2026-12-30T15:36:27Z · NOTA · hueco: si el Vendedor ve qué facturas están sin pagar, puede calcular la deuda → S3.Qa1
- 2026-12-30T15:36:27Z · NOTA · S2 cerrada → SPEC §2. S3.LOTE y S3.R1 presentados, pendientes de respuesta
- 2026-12-30T15:37:08Z · S3.LOTE ✅ · confirmado, con una corrección a S2: el Cajero también archiva ("el administrador no siempre está"); se entiende que también recupera, dicho al usuario
- 2026-12-30T15:37:08Z · S3.R1 ✅ · Qa1 el Vendedor ve las facturas y su valor, sin cuáles están pagadas; arriba, «Debe» o «Al día» · Qa2 obligatorios nombre y teléfono ("sin teléfono no me sirve"); NIT o cédula al facturar a su nombre; correo, dirección, ciudad y notas opcionales; «Consumidor final» no lleva teléfono · Qa3 límite y plazo de fiado opcionales, pero BLOQUEAN la venta si se pasa, salvo que el Dueño la autorice (rechaza que solo avise) · Qa4 los cambios en Clientes se registran
- 2026-12-30T15:37:08Z · CANON · PROGRAMA.md: T-12 incluye Clientes; fila Cajero con archivar y recuperar. SPEC §2 corregido
- 2026-12-30T15:37:08Z · NOTA · hueco: si el Administrador puede subir el límite, se salta la autorización del Dueño → S3.Qa7
- 2026-12-30T15:37:08Z · NOTA · S3.R2 presentada, pendiente de respuesta
- 2026-12-30T15:37:36Z · S3.R2 ✅ · "Sí a todo" · Qa5 bloquea el Fiado que supere el límite o si hay una factura vencida; si paga en el momento, se vende siempre · Qa6 la factura queda en borrador, aviso al Dueño, aprueba o rechaza desde el teléfono, solo para esa venta y registrado · Qa7 límite y plazo, solo el Dueño (sustituye a "Dueño y Administrador" de S3.Qa3) · Qa8 teléfono repetido: avisa y enseña el existente, deja crear
- 2026-12-30T15:37:36Z · CANON · «Fiado» al glosario; PROGRAMA.md: fila Administrador
- 2026-12-30T15:37:36Z · NOTA · S3.R3 presentada, pendiente de respuesta
- 2026-12-30T15:38:29Z · S3.R3 ✅ · Qa9 el archivado que debe sigue en la lista de deudas y puede pagar · Qa10 unir repetidos, Dueño o Administrador · Q5 prioridades: el Fiado pasa a P1 ("es por lo que más plata pierdo"; rechaza P2), unir repetidos P3, lo demás P1
- 2026-12-30T15:38:29Z · NOTA · S3 cerrada → SPEC §3 y MODULO.md. Sin dependencia circular: facturas lee este contrato, aplica el freno, envía el aviso y aporta facturas y deuda a la ficha
- 2026-12-30T15:38:29Z · NOTA · hueco: con límite opcional, un Cliente sin límite no tiene freno → S4.Qa1. S4.LOTE y S4.R1 presentados, pendientes de respuesta
- 2026-12-30T15:39:22Z · S4.LOTE ✅ · confirmado, con SC-4 y sin Fiado para «Consumidor final»
- 2026-12-30T15:39:22Z · S4.R1 ✅ · Qa1 límite y plazo generales; sin ellos, todo Fiado pide autorización · Qa2 Deuda anterior, la apunta solo el Dueño y cuenta para el límite · Qa3 la autorización vale solo ese día (rechaza el final del día siguiente); si cambia el importe, otra vez · Qa4 borrar exige escribir el nombre; se borran borradores y cotizaciones; no se deshace
- 2026-12-30T15:39:22Z · NOTA · S4 cerrada → SPEC §1 (SC-4), §3 y §4, MODULO.md
- 2026-12-30T15:39:22Z · NOTA · S5.LOTE, S6.LOTE y S6.R1 presentados (S5 no tiene nada propio que preguntar), pendientes de respuesta
- 2026-12-30T15:39:47Z · S5.LOTE ✅ · S6.LOTE ✅ · heredado sin excepciones
- 2026-12-30T15:39:47Z · S6.R1 ✅ · "Sí a todo" · Qa1 descargar la lista, solo el Dueño y registrado · Qa2 casilla de autorización de datos con fecha, no frena la venta · Qa3 sin tope de Clientes; preparado para 5.000 por Empresa
- 2026-12-30T15:39:47Z · NOTA · S5 y S6 cerradas → SPEC. Fase de cierre: validar y verificar
- 2026-12-30T15:41:49Z · NOTA · G1 PASS · sf-verify (sub-agente, spec completo): 10 hallazgos, 4 bloqueantes y 6 advertencias. No verificado: contrato de usuarios (vacío), reglas de la DIAN y de protección de datos
- 2026-12-30T15:41:49Z · NOTA · corregidos sin decisión del usuario: dueño de la deuda pendiente (facturas), «Consumidor final» protegido, dependencia de registro, T-16, autorización válida el día en que el Dueño aprueba
- 2026-12-30T15:41:49Z · NOTA · CIERRE.R1 presentada (NIT, archivado, plazo, fecha de la Deuda anterior) con 3 advertencias; pendiente de respuesta
- 2026-12-30T15:42:27Z · CIERRE.R1 ✅ · "Sí a todo, y los tres detalles bien así" · Qa1 sin NIT ni cédula, «Consumidor final» y pagar en el momento; para Fiado, obligatorios · Qa2 el Vendedor recupera un archivado al atenderlo · Qa3 límite y plazo, siempre juntos · Qa4 la Deuda anterior lleva fecha y frena si se pasa · A, B y C confirmadas
- 2026-12-30T15:42:27Z · NOTA · aplicado a SPEC, MODULO.md y PROGRAMA.md; los 10 hallazgos de sf-verify, resueltos; releído en el hilo, sin segunda pasada del sub-agente
- 2026-12-30T15:42:27Z · NOTA · revisión final presentada, pendiente de aprobación
- 2026-12-30T15:42:57Z · NOTA · revisión final aprobada ("Aprobado")
- 2026-12-30T15:42:57Z · EMIT · docs/spec/clientes/SPEC.md · docs/spec/clientes/CONTRATO.md
- 2026-12-30T15:42:57Z · CORTE · módulo clientes cerrado → siguiente: sesión nueva, módulo registro
- 2026-12-30T16:00:14Z · NOTA · repaso por T-1, T-3, T-17 y varios Dueños, pedido por el usuario desde la sesión de usuarios: 3 hallazgos, corregidos los que se deducían; pendiente qué respuesta vale si dos Dueños contestan distinto a un Fiado (CIERRE.R2 de usuarios)
- 2026-12-30T16:00:52Z · S3.R · desde CIERRE.R2 de usuarios: en un Fiado vale la primera respuesta de un Dueño; los demás ven quién respondió
- 2026-12-30T16:01:16Z · EMIT · reemitido tras el repaso (aprobado por el usuario): docs/spec/clientes/
- 2026-12-30T18:06:53Z · NOTA · repaso por REVISAR.md: el aviso de Fiado llega en la campanita y por correo y lo envía Notificaciones; al unir Clientes, los mensajes pasan a la ficha que queda y sigue valiendo si en una se pidió no recibirlos
