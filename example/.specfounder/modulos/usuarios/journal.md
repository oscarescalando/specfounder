# Journal — Facturador · Usuarios y permisos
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

- 2026-12-30T15:50:24Z · SEL · módulo usuarios abierto (hereda del programa)
- 2026-12-30T15:51:29Z · S1.LOTE ✅ · lote confirmado sin cambios (qué es, Dueño como usuario principal, T-1, T-12/CP-3, sin perfiles propios) · Q4 acepta las 3 medidas (entrar en < 3 min desde la invitación; nadie hace lo que su perfil no permite, tampoco por enlace; acceso quitado en < 1 min) · Q5 fuera: horarios y asistencia, permisos por local, Facebook; entrar con Google SÍ, en la primera versión («mi gente siempre olvida las contraseñas») · Qa1 Usuario y Cuenta como se propuso
- 2026-12-30T15:51:29Z · CANON · «Usuario» y «Cuenta» en el glosario; Cuenta ya no se evita salvo para la Empresa
- 2026-12-30T15:51:29Z · NOTA · al olvidar contraseñas: en S3/S4 definir cómo se recupera la entrada sin Google
- 2026-12-30T15:52:20Z · S2.LOTE ✅ · tabla de perfiles y T-2 confirmados sin cambios · Qa1 puede haber varios Dueños (el usuario tiene un socio); siempre queda al menos uno · Qa2 ❌ recomendación corregida: el Administrador SÍ puede nombrar a otro Administrador («si yo estoy de viaje»); nombrar Dueños, «solo yo» · Qa3 los permisos se suman · Qa4 lista de Usuarios: Dueño, Administrador y Contador
- 2026-12-30T15:52:20Z · NOTA · sin resolver, a S2.R2: ¿el socio, como Dueño, también puede nombrar Dueños? («solo yo» choca con Qa1) · ¿el Administrador también quita a otro Administrador?
- 2026-12-30T15:52:20Z · NOTA · el usuario pregunta si una oficina contable externa puede compartir una clave: choca con «siempre se sabe quién hizo qué» (Visión, CP-3) y con «Cuenta» = de una persona. Propuesta: una Cuenta por persona y que el Contador no gaste el tope del plan; decidir en S2.R2
- 2026-12-30T15:53:01Z · S2.R2 ✅ · Qa5 todos los Dueños pueden lo mismo; al nombrar o quitar uno se avisa a todos («solo yo» quería decir el Dueño, no la administradora) · Qa6 quitar Administradores, solo un Dueño; al nombrar uno se avisa a los Dueños · Qa7 ❌ corregida: un solo Contador por Empresa no gasta tope («tres gratis me parece mucho»), los demás cuentan · Qa8 Dueño único sin acceso: lo ayuda el Administrador de Facturador con documentos, motivo, registro y aviso al correo anterior y a los Administradores · clave compartida descartada: cada persona, su Cuenta
- 2026-12-30T15:53:01Z · NOTA · sección 2 cerrada → SPEC.draft.md §2
- 2026-12-30T15:53:33Z · S3.LOTE ✅ · lote confirmado sin cambios · Q1/Q5 áreas P1: entrar y recuperar el acceso; invitar; perfiles y accesos; y también aparatos con la sesión abierta, que sube de P2 a P1 («a mí ya me robaron uno») · Qa1 invitación por correo con enlace copiable, 7 días, solo para ese correo: vale para los demás, NO para Meseros (sin correo, cambian cada mes, una misma tablet para todos; pide «entrar con un número») · Qa2 la invitación pendiente ocupa sitio; al cancelar o caducar se libera; repetirla renueva la primera · Qa3 lo hecho queda en la Empresa con su nombre; la Cuenta no se borra; si vuelve, invitación nueva
- 2026-12-30T15:53:33Z · NOTA · entrar con número abre una excepción a T-1 (Usuario sin Cuenta): si se acepta S3.R2, cambiar T-1 y el glosario
- 2026-12-30T15:54:02Z · S3.R2 ✅ · Qa4 Meseros sin correo: nombre + número secreto de 4 cifras, solo en un aparato autorizado por Dueño o Administrador; ocupan sitio del plan · Qa5 entran con número Meseros y Cajeros · Qa6 número provisional que se cambia al entrar, nadie más lo ve, otro provisional si se olvida, 5 fallos = 15 min de bloqueo; ❌ 1 minuto sin uso es muy poco («los sábados sería un infierno»): cada Empresa pone su tiempo · Qa7 cerrar sesiones desde otro aparato, desautorizar la tablet, sacar a los Usuarios que cada uno maneja, y volver a pedir contraseña o Google para lo delicado
- 2026-12-30T15:54:02Z · CANON · «Número secreto» y «Aparato autorizado» en el glosario; «Usuario» incluye a quien entra sin Cuenta
- 2026-12-30T15:54:40Z · S3.R3 ✅ · Qa8 tiempo sin uso: 5 min por defecto, de 1 a 30, no se quita; lo ponen Dueño o Administrador; botón «Cambiar de persona» · Qa9 contraseña olvidada: enlace al correo, 1 hora, un solo uso, cierra las demás sesiones; Google con el mismo correo = misma Cuenta · Qa10 de número a otro perfil: invitación por correo, mismo Usuario e historial, sigue como estaba hasta aceptar · Qa11 si sobran Usuarios y no se elige («lo que tú digas»): siguen los más antiguos, primero los Dueños; el resto en pausa; cualquier Dueño entra solo para elegir o subir de plan; al subir vuelven los que quepan
- 2026-12-30T15:54:40Z · NOTA · sección 3 cerrada → SPEC.draft.md §3 · el usuario tiene prisa (abre el local): rondas cortas
- 2026-12-30T15:55:18Z · S4.LOTE ✅ · cinco flujos confirmados · Q3 fallos aceptados (tope lleno, invitación caducada o de otro correo, correo ya Usuario, dos Dueños a la vez) · Qa1 al quitar a alguien, pedido y caja siguen: otro continúa el pedido; la caja la cierra Dueño o Administrador; se avisa antes · Qa2 10 fallos = 15 min de espera y correo; correo al entrar desde un aparato nuevo
- 2026-12-30T15:55:18Z · CANON · cambia S2.R2 Qa6: un Administrador SÍ puede quitar a otro Administrador, pero solo al que nombró él; a los demás, solo un Dueño (lo pide el usuario) → SPEC §2 corregida
- 2026-12-30T15:55:18Z · NOTA · sección 4 cerrada → SPEC.draft.md §4
- 2026-12-30T15:55:42Z · S5.LOTE ✅ · S6.LOTE ✅ · heredados sin cambios · S2.R3 ✅ el Administrador quita a los que nombró él y a los que estos nombraron a su vez · S3.R4 ✅ una persona puede borrar su Cuenta, confirmando con contraseña o Google; lo hecho sigue a su nombre; el único Dueño antes nombra a otro o cierra la Empresa
- 2026-12-30T15:55:42Z · NOTA · secciones 5 y 6 cerradas → SPEC.draft.md; contrato escrito en MODULO.md; phase=cierre
- 2026-12-30T15:57:42Z · NOTA · sf-verify (spec completo): 10 hallazgos, 4 bloquean. Corregidos por salir de lo ya decidido: tope y trabajo abierto en el contrato (1), Empresa cerrada: solo entra un Dueño a recuperar o descargar (5), tope también al cambiar perfiles y en el alta sin correo (6a), la elección de quién sigue incluye un Dueño (9), cancelar o repetir invitaciones con los límites de cada perfil (10). A CIERRE.R1: regla de permisos para todos y excepción de T-3/ADR-0001 (2, 3), confirmar y cambiar el correo (4, 8), ceder la Empresa en Gratis (6b), Meseros sin mesas (7)
- 2026-12-30T15:57:42Z · NOTA · no verificado: contratos de registro y notificaciones (vacíos). Supuesto para el abogado: conservar el nombre de quien borró su Cuenta
- 2026-12-30T15:58:12Z · CIERRE.R1 ✅ · 1 al crear la Cuenta, nombre y Google, o contraseña y código al correo; el correo nuevo se confirma; si lo cambia el Administrador de Facturador, se cierran todas las sesiones y se avisa a las demás Empresas · 2 traspaso: al aceptar la persona nueva, pasa a Dueña y el anterior sale · 3 sin mesas, los Meseros quedan en pausa y no ocupan sitio; vuelven si caben; sin mesas no se crean · 4 sí a las dos reglas comunes; «da el repaso» a empresas y clientes
- 2026-12-30T16:00:14Z · NOTA · sf-verify, segunda pasada: 6 hallazgos, 1 bloqueaba (tope al aceptar una invitación); todos se deducían de lo decidido y están corregidos
- 2026-12-30T16:00:52Z · CIERRE.R2 ✅ · 1 en un Fiado vale la primera respuesta y el otro Dueño ve quién contestó · 2 registrar una Empresa con Google, sin confirmar el correo · 3 el Administrador de Facturador solo mira; única excepción, el correo del Dueño único
- 2026-12-30T16:01:16Z · CIERRE ✅ · revisión final aprobada, con los cambios en empresas y clientes
- 2026-12-30T16:01:16Z · EMIT · docs/spec/usuarios/SPEC.md · CONTRATO.md
- 2026-12-30T16:01:16Z · CORTE · módulo cerrado → siguiente: sesión nueva, módulo registro
- 2026-12-30T18:00:01Z · NOTA · tope de usuarios: subir de plan solo se ofrece al Dueño; al Administrador, «Pídeselo al Dueño» o quitar a quien él puede quitar (SPEC §3 Invitar y dar de alta, §4 error del paso 1 de invitar)
- 2026-12-30T18:01:07Z · NOTA · invitación aceptada sin sitio en el Plan: aviso en la campanita a quien invitó y a los Dueños, una vez a cada uno (SPEC §4 error del paso 3 de invitar, §5 integraciones; MODULO «Consume»: avisar al equipo)
- 2026-12-30T18:06:52Z · NOTA · repaso por REVISAR.md: sin cambios en SPEC ni MODULO; «Dueños y Administradores» ya está en «Expone» y el SPEC hereda T-17 (§6); el módulo no usa WhatsApp ni define qué incluye el Plan
