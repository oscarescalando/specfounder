# Journal — Facturador · Empresas
<!-- SOLO-APPEND: añade líneas al final; NUNCA edites, reordenes ni borres las existentes.
     Formato de línea:  - <timestamp ISO> · <PREFIJO> · <resumen en una línea>
     Prefijos:
       SEL          selección inicial (dominio, metodología, modo, decisión de versionado de .specfounder/)
       SOL          solicitud registrada o aprobada (sf-solicitud)
       MAP          resultado de exploración/mapeo (sf-map)
       S{n}.Q{m} ✅/❌  decisión de entrevista (recomendación aceptada/rechazada)
       S{n}.R{m}    ronda de entrevista: hasta 4 preguntas con sus respuestas
       S{n}.LOTE    confirmación por lotes (modo existente)
       CANON        término canonizado o contradicción resuelta
       ADR-NNNN     decisión irreversible registrada
       EMIT         artefactos emitidos y sus rutas
       CORTE        cierre de sesión por fase, con la siguiente acción
       NOTA         nota libre de retomada
-->

- 2026-12-30T15:11:42Z · SEL · módulo empresas abierto (hereda del programa)
- 2026-12-30T15:11:51Z · NOTA · el usuario elige empezar por este módulo ("Empresas, dale")
- 2026-12-30T15:11:51Z · NOTA · S1.LOTE presentado, pendiente de confirmar: propósito (registrar cada Empresa, su Versión y su dirección propia) · usuario principal: Dueño · registro (T-5) · dirección (T-4) · cambio de Versión sin perder datos (§ Ediciones) · descarga, cierre y 90 días (T-13) · criterios CP-1 y CP-4 · fuera: dominio propio (T-4), catálogo público, países distintos de Colombia; en otros módulos: usuarios y perfiles, planes/extras/cobro, panel interno
- 2026-12-30T15:12:15Z · S1.LOTE ✅ · confirmado ("Bien"), con un añadido: cada Empresa puede poner su logo y sus colores en su página
- 2026-12-30T15:12:15Z · NOTA · S1.R1 formulada, sin responder; las recomendaciones están en session.md. Al decidir dónde se ven logo y colores, declararlo en Expone de MODULO.md (lo usarían facturas y notificaciones)
- 2026-12-30T15:12:44Z · S1.R1 ✅ · "Sí a todo": Qa1 logo y colores en lo que ve el Cliente (página de su factura, factura descargable, correos) y en la pantalla de entrada; en las de trabajo, solo el logo · Qa2 logo y dos colores (principal y secundario), sin tocar textos, letra ni distribución; el sistema ajusta el color del texto si no se lee · Qa3 no se piden al registrarse; mientras tanto, nombre de la Empresa y colores de Facturador · Q4 criterios SC-1 a SC-4
- 2026-12-30T15:12:44Z · NOTA · sección 1 cerrada → SPEC.draft.md §1; Expone y Entidades iniciales en MODULO.md
- 2026-12-30T15:12:44Z · NOTA · S2.LOTE presentado, pendiente de confirmar (contenido en session.md)
- 2026-12-30T15:13:35Z · S2.LOTE ✅ · confirmado con una corrección: la Versión y la dirección solo las cambia el Dueño ("eso es delicado"); el Administrador cambia datos, logo y colores. Confirmado también que quien registra una Empresa queda como su Dueño
- 2026-12-30T15:13:35Z · CANON · excepción al perfil Administrador de PROGRAMA.md ("todo, menos el plan"): en empresas quedan reservadas al Dueño la Versión, la dirección, la descarga de todos los datos y el cierre → SPEC §2 y Expone de MODULO.md (lo lee usuarios)
- 2026-12-30T15:13:35Z · NOTA · sección 2 cerrada → SPEC.draft.md §2
- 2026-12-30T15:13:35Z · NOTA · por resolver en S5: el registro envía un correo de confirmación y crea la cuenta del Dueño, pero notificaciones y usuarios dependen de empresas (evitar dependencia circular)
- 2026-12-30T15:13:35Z · NOTA · S3.LOTE presentado, pendiente de confirmar (contenido en session.md)
- 2026-12-30T15:13:56Z · S3.LOTE ✅ · confirmadas las 5 áreas y sus prioridades: Registro (P1), Dirección propia (P1), Datos y Versión (P1), Logo y colores (P2), Descarga y cierre (P2); los cambios quedan en el registro (T-12)
- 2026-12-30T15:13:56Z · NOTA · S3.R1 formulada, sin responder; preguntas y recomendaciones en session.md
- 2026-12-30T15:14:27Z · S3.R1 ✅ · "Sí a todo", con un cambio en la 4 · Qa1 registro mínimo: nombre, correo y contraseña de la persona; nombre, tipo de negocio y dirección de la Empresa; NIT o cédula, dirección física, ciudad y teléfono, antes de la primera factura · Qa2 lo que la nueva Versión no trae se guarda y se consulta sin cambiarlo; aviso previo al Dueño; vuelve a funcionar si regresa o lo contrata como Extra · Qa3 un archivo con tablas de Excel y facturas en PDF; se prepara y se avisa por correo · Qa4 en los 90 días el equipo no entra, el Dueño solo descarga o recupera, no se cobra el Plan, dirección reservada; los Clientes ven Y PAGAN sus facturas ("si me deben plata la empresa la quiere cobrar igual")
- 2026-12-30T15:14:27Z · NOTA · consecuencia para cobros y facturas: con la Empresa cerrada, el enlace y el pago siguen activos y el cobro se registra → Expone de MODULO.md
- 2026-12-30T15:14:27Z · NOTA · sección 3 cerrada → SPEC.draft.md §3
- 2026-12-30T15:14:27Z · NOTA · S4.LOTE presentado, pendiente de confirmar (contenido en session.md)
- 2026-12-30T15:14:47Z · S4.LOTE ✅ · confirmados los 5 flujos: registrar (con dirección ocupada: avisa y pide otra), cambiar dirección, cambiar Versión, descargar, cerrar y volver
- 2026-12-30T15:14:47Z · NOTA · S4.R1 formulada, sin responder; preguntas y recomendaciones en session.md
- 2026-12-30T15:15:19Z · S4.R1 ✅ · "Sí a todo" · Qa1 reenviar o corregir el correo; enlace válido 24 horas; dirección apartada 7 días, luego se libera · Qa2 contraseña otra vez al cambiar dirección, cambiar Versión, descargar y cerrar, con correo al Dueño tras cada una · Qa3 a los 90 días el enlace deja de funcionar y las facturas sin pagar se borran salvo lo legal; al cerrar se muestra cuánto le deben y se ofrece la descarga; avisos 30 y 7 días antes · Qa4 descarga disponible 7 días, solo para el Dueño con sesión iniciada; reintenta y, si sigue fallando, avisa al Dueño y al Administrador de Facturador
- 2026-12-30T15:15:19Z · NOTA · sección 4 cerrada → SPEC.draft.md §4
- 2026-12-30T15:15:19Z · NOTA · S5.LOTE presentado, pendiente de confirmar (contenido en session.md); incluye la propuesta para evitar la dependencia circular con usuarios, notificaciones, facturas y cobros
- 2026-12-30T15:15:45Z · S5.LOTE ✅ · confirmado ("De eso no entiendo mucho, confirmado"): Empresas anuncia lo que pasa y los demás módulos reaccionan; cada módulo entrega sus datos para la descarga y el cierre; descarga y borrado en segundo plano
- 2026-12-30T15:15:45Z · NOTA · supuesto sin validar: el usuario aceptó S5 sin criterio técnico; que lo revise el programador antes del plan
- 2026-12-30T15:15:45Z · NOTA · sección 5 cerrada → SPEC.draft.md §5; anuncios y entrega de datos en Expone de MODULO.md
- 2026-12-30T15:15:45Z · NOTA · por aclarar en S6.R1: T-12 (registro de cambios, 5 años) frente a T-13 (a los 90 días se borra todo, salvo lo legal), y qué pasa con lo borrado que sigue en las copias de seguridad (T-14)
- 2026-12-30T15:15:45Z · NOTA · S6.LOTE presentado, pendiente de confirmar (contenido en session.md)
- 2026-12-30T15:16:02Z · S6.LOTE ✅ · confirmado: tamaño, velocidad, datos separados, copias y avisos, registro no modificable (heredados); solo español y con conexión a internet
- 2026-12-30T15:16:02Z · NOTA · S6.R1 formulada, sin responder; preguntas y recomendaciones en session.md
- 2026-12-30T15:16:23Z · S6.R1 ✅ · "Sí a todo" · Qa1 el registro de cambios se borra con la Empresa a los 90 días, salvo lo legal; en las copias desaparece como mucho 30 días después · Qa2 dirección de 3 a 30 caracteres, letras sin tildes ni ñ, números y guiones; propuesta a partir del nombre; nombres reservados · Qa3 logo PNG o JPG hasta 2 MB; si no sirve, explica por qué y deja el anterior · Qa4 descarga lista en menos de 1 hora en 95 de cada 100 casos; una a la vez por Empresa
- 2026-12-30T15:16:23Z · CANON · T-12, T-13 y T-14 aclaradas en PROGRAMA.md
- 2026-12-30T15:16:23Z · NOTA · sección 6 cerrada → SPEC.draft.md §6; empieza el cierre
- 2026-12-30T15:16:56Z · NOTA · validar_spec.py PASS (10 comprobaciones) y programa.py validar PASS
- 2026-12-30T15:16:56Z · NOTA · sf-verify (spec completo, hecho en el hilo): 3 huecos por resolver con el usuario → ronda S4.R2; 1 término corregido
- 2026-12-30T15:16:56Z · CANON · «cuenta» es la de la persona (T-1); lo que se cierra es la Empresa: corregido en SPEC, MODULO.md y T-13
- 2026-12-30T15:16:56Z · NOTA · para otros módulos: planes (cobro anual al cerrar o recuperar; Extra que la nueva Versión ya trae), usuarios (perfil Mesero al dejar Restaurantes), factura-electronica (si el trámite de la DIAN permite cumplir CP-1 en 15 minutos)
- 2026-12-30T15:16:56Z · NOTA · S4.R2 formulada, sin responder; preguntas y recomendaciones en session.md
- 2026-12-30T15:17:22Z · S4.R2 ✅ · "Sí a todo, muy bien visto lo de los enlaces" · Qa5 la dirección anterior lleva a la nueva mientras la Empresa exista; una dirección usada nunca se da a otra (sustituye a los 90 días de T-4 y SC-3) · Qa6 quien ya tiene cuenta registra otra Empresa con ella, solo con los datos de la Empresa · Qa7 sin NIT y demás datos: borrador sí, emitir no; aviso al Dueño y al Administrador
- 2026-12-30T15:17:22Z · NOTA · corregidos SPEC §1, §3, §4 y §6, MODULO.md y T-4; sin hallazgos bloqueantes. Revisión final presentada, pendiente de aprobación
- 2026-12-30T15:17:36Z · NOTA · revisión final aprobada ("Aprobado"); pide los documentos y la página HTML para enseñársela a su socio
- 2026-12-30T15:17:54Z · EMIT · docs/spec/empresas/SPEC.md · docs/spec/empresas/CONTRATO.md
- 2026-12-30T15:17:54Z · CORTE · módulo empresas cerrado → siguiente: sesión nueva, módulo registro
- 2026-12-30T16:00:14Z · NOTA · repaso por T-1, T-3, T-17 y varios Dueños, pedido por el usuario desde la sesión de usuarios: 7 hallazgos, corregidos los que se deducían; pendiente si uno se puede registrar con Google (CIERRE.R2 de usuarios)
- 2026-12-30T16:00:52Z · S3.R · desde CIERRE.R2 de usuarios: la Empresa se puede registrar también con Google, sin confirmar el correo
- 2026-12-30T16:01:16Z · EMIT · reemitido tras el repaso (aprobado por el usuario): docs/spec/empresas/
- 2026-12-30T18:07:00Z · NOTA · repaso por REVISAR.md: la descarga lista se avisa en la campanita y por correo; con la Empresa cerrada, sus Clientes solo reciben por correo el recibo de pago y el aviso de pago fallido (SPEC y MODULO)
