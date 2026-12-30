# SPEC — Facturador · Notificaciones

> Especificación neutral de metodología (capa de fundación SDD). Hereda de PROGRAMA.md; aquí solo va lo propio del módulo.

---

## 1. Visión del Producto

- **Visión:** Notificaciones hace que cada aviso llegue a quien lo necesita y por donde lo va a ver. El equipo de una Empresa los recibe dentro de Facturador, en la campanita, y los importantes también por correo. Los Clientes reciben sus mensajes por correo o por WhatsApp, y siempre saben cómo contactar con la Empresa.
- **Usuario principal:** el equipo de cada Empresa, que recibe avisos y envía mensajes a sus Clientes.
- **Problema que resuelve:** que una factura, un aviso o una invitación se pierda sin que nadie se entere.

### WhatsApp
- Solo se usa para los Clientes, nunca para el equipo de una Empresa. La única excepción es avisar al Administrador de Facturador si se cae el correo (T-14).
- Sale del número de Facturador. En Básico y Pro, cada Empresa puede conectar el suyo; entonces no hay tope y paga ella. En Gratis no hay WhatsApp, tampoco con número propio: si una Empresa baja a Gratis, su número queda guardado y en pausa, y vuelve a funcionar cuando sube de Plan.
- Con el número de Facturador, al mes: Gratis ninguno, Básico 300, Pro 1.500. Al llegar al tope, los mensajes salen por correo.
- **Paquete de mensajes:** 1.000 mensajes. Lo compra solo el Dueño, en Básico y Pro, con un pago único; nunca se compra solo. Se gastan primero los del Plan y después los del paquete que venza antes. Lo no usado vence al año de la compra, también si la Empresa baja a Gratis, donde no se puede gastar. El precio lo fija el módulo planes.
- El Dueño y el Administrador reciben un aviso al 80 % del tope y otro al agotarlo; el del Dueño trae el botón para comprar.
- Si no se puede enviar por WhatsApp y el Cliente no tiene correo, quien hace la factura ve el aviso y puede copiar el enlace. La factura se emite igual.

### Respuestas de los Clientes
- Con el número de la Empresa, llegan a su WhatsApp.
- Con el número de Facturador, el Cliente recibe una respuesta automática con el nombre y el teléfono de cada Empresa que le ha escrito desde ese número, la más reciente primero. Cada mensaje lleva también el teléfono de la Empresa que lo envía.
- Por correo, llegan a la dirección que elija el Dueño o, si no elige, a la suya.

### Criterios de éxito (medibles, agnósticos de tecnología)
- **SC-1:** El 95 % de los mensajes sale en menos de 1 minuto. No cuentan los recordatorios de deuda que esperan su horario ni los 15 minutos de espera del aviso de pago fallido.
- **SC-2:** Ningún mensaje se envía dos veces por error.
- **SC-3:** El 100 % de los fallos de entrega los ve quien envió el mensaje o, si salió solo, a quien le toque según la sección 3.

### Fuera de alcance (v1)
- Publicidad y envíos masivos.
- SMS.
- Leer o contestar las respuestas de los Clientes dentro de Facturador.

### Supuestos
- Una Empresa puede conectar su número y seguir usándolo en su teléfono; lo comprueba el programador con el proveedor de WhatsApp.
- Cada mensaje de WhatsApp cuesta unos US$0,0020 desde 2027, más impuestos y lo que cobre un intermediario; se valida con la tarifa oficial.

---

## 2. Usuarios y Casos de Uso

- **Todo Usuario:** ve sus avisos en la campanita, recibe por correo los importantes y apaga los correos que no quiera, menos los de seguridad, falta de pago y límites del Plan. La campanita no se apaga.
- **Dueño:** recibe los avisos del Plan, sus límites y la falta de pago; compra Paquetes de mensajes; elige a qué correo contestan los Clientes; conecta o quita el número de WhatsApp de la Empresa.
- **Administrador:** conecta o quita el número de WhatsApp de la Empresa y recibe, como el Dueño, los avisos de tope de WhatsApp y de número caído. No compra paquetes.
- **Dueño, Administrador, Vendedor y Cajero:** envían facturas a los Clientes y ven si algo no llegó.
- **Contador:** reenvía a un Cliente una factura ya emitida, solo al correo o teléfono que tiene guardado.
- **Mesero:** no envía facturas.
- **Mesero o Cajero con Número secreto:** ve en la campanita solo sus avisos y solo después de poner su número.
- **Acciones solo de admin:** el Administrador de Facturador recibe un aviso inmediato si una Empresa no puede entrar, facturar o cobrar, o si el correo o WhatsApp se cae para todas (T-14).
- **Usuario anónimo (no autenticado):** el Cliente recibe el enlace a su factura, puede contestar y puede pedir, desde cualquier mensaje, que no le escriban. Entonces no recibe WhatsApp, recordatorios de deuda ni avisos de pago fallido; lo demás le llega solo por correo. La Empresa lo ve y puede volver a activarlo cuando él se lo diga; queda registrado quién y cuándo (T-12), y el Cliente puede pedirlo otra vez.

Si el número de la Empresa se quita o deja de funcionar, los mensajes salen del número de Facturador, con el tope del Plan.

---

## 3. Funcionalidades por Módulo

### Área: Avisos al equipo — Prioridad: P1
- El Usuario puede ver sus avisos en la campanita y apagar los correos que no quiera, con las excepciones de la sección 2.
- El sistema envía además por correo solo lo importante: seguridad de la Cuenta e invitaciones; Plan, límites y falta de pago; cierre y borrado de la Empresa; número de WhatsApp caído; petición a los Dueños de autorizar un Fiado; y descarga de datos lista o fallida.
- El sistema borra los avisos de la campanita a los 90 días.

### Área: Correo a Clientes — Prioridad: P1
- El Dueño, el Administrador y el Cajero pueden enviar a un Cliente la factura, la nota de crédito, el recibo de su pago, la cotización y el recordatorio de deuda; el Vendedor, solo facturas y cotizaciones. El Contador solo reenvía facturas ya emitidas. El sistema le envía además el aviso de pago fallido. No hay otros mensajes para Clientes.
- El sistema envía la factura por correo y también por WhatsApp, si el Plan lo incluye y queda tope. Los demás mensajes van por uno solo: WhatsApp si se puede y, si no, correo. Quien envía puede cambiarlo cada vez.
- El sistema envía el aviso de pago fallido a los 15 minutos, solo si en ese tiempo el Cliente no ha pagado, con el enlace para volver a intentarlo. Como mucho, uno al día por factura.
- El sistema envía los recordatorios de deuda de lunes a viernes de 7 a 19 y los sábados de 8 a 15, nunca en domingo ni festivo; los demás mensajes, a cualquier hora. Como mucho, un recordatorio por semana y Cliente, con todo lo que debe junto. Cuándo empiezan y quién los enciende lo decide el módulo cobros.
- El sistema, si alguien reenvía una factura que se envió hace menos de 5 minutos, dice quién la envió y cuándo, y pide confirmar.
- El sistema reintenta durante 1 hora lo que no sale. Si el correo o WhatsApp se cae para todas las Empresas, envía por la otra vía lo que pueda y lo demás espera hasta 24 horas; a la hora avisa a quien lo envió o, si salió solo, a quien avisaría de su fallo. Con la Empresa cerrada no hay otra vía: su mensaje espera al correo. Un recordatorio de deuda retenido respeta su horario y no sale si el Cliente ya pagó. Si un mensaje que iba solo por WhatsApp no llega, lo envía por correo.
- El sistema avisa en la campanita a quien envió un mensaje cuando no llegó por ninguna vía. Si el mensaje salió solo (recibo de un pago hecho por el enlace, pago fallido, recordatorio automático), avisa a quien emitió la factura; si es solo Vendedor, ya no tiene acceso a la Empresa o el mensaje reúne varias facturas, al Dueño y al Administrador. Con la Empresa cerrada, avisa a los Dueños por correo; ese correo solo informa. Desde el aviso, esa persona puede reenviarlo, copiar el enlace o, si su perfil lo permite, corregir los datos del Cliente.
- El Usuario puede ver la lista de mensajes enviados, con el resultado de cada vía: Dueño, Administrador, Contador y Cajero, entera; el Vendedor, solo facturas y cotizaciones, sin recordatorios ni importes de deuda; el Mesero no la ve.
- El sistema, mientras la Empresa está cerrada (90 días), solo envía a sus Clientes el recibo de pago y el aviso de pago fallido, por correo. No envía recordatorios de deuda.
- El sistema, cuando se unen dos fichas de Cliente, pasa los mensajes enviados a la que queda. Si en una de las dos se pidió no recibir mensajes, sigue valiendo.
- El sistema guarda los mensajes enviados 5 años. Los de un Cliente borrado se quitan (T-16) y los de una Empresa borrada, todos (T-13).

### Área: WhatsApp con el número de Facturador — Prioridad: P1
- El sistema cuenta los mensajes del mes y aplica el tope del Plan y los Paquetes de mensajes (sección 1). Una factura enviada por las dos vías gasta un solo mensaje. Solo gastan los WhatsApp que llegan; la respuesta automática no gasta.
- El sistema avisa al Dueño y al Administrador al 80 % y al agotarse.

### Área: No escribir a quien lo pide — Prioridad: P1
- El Cliente puede pedir desde cualquier mensaje que no le escriban. Vale solo para esa Empresa. Si bloquea el número de Facturador en su teléfono, los mensajes de todas las Empresas que lo usan le llegan por correo.
- El Usuario puede ver que un Cliente lo pidió y volver a activarlo cuando él se lo diga; queda registrado (T-12).

### Área: WhatsApp con el número de la Empresa — Prioridad: P3
- El Dueño o el Administrador pueden conectar o quitar el número de la Empresa, en Básico y Pro. Con él no hay tope. En Gratis queda en pausa (sección 1). El mismo número puede estar en varias Empresas: cada una lo confirma con su código, quitarlo en una no afecta a las demás y ninguna ve que otra lo usa.
- El sistema, si ese número falla, envía desde el de Facturador con el tope del Plan y avisa a los dos.

---

## 4. Flujos de Usuario

### Flujo: Enviar una factura
1. El Usuario emite o reenvía la factura.
2. El sistema la envía por correo y por WhatsApp, según el Plan, el tope y lo que el Cliente haya pedido.
3. El Usuario ve en la lista de enviados si llegó por cada vía.
- **[Error en paso 1: se envió hace menos de 5 minutos]:** El sistema dice quién la envió y cuándo, y pide confirmar.
- **[Error en paso 2: no llega por ninguna vía]:** El sistema reintenta 1 hora y después avisa a quien la envió, que puede reenviarla, copiar el enlace o, si su perfil lo permite, corregir los datos.
- **[Error en paso 2: el correo o WhatsApp se cae para todas las Empresas]:** El sistema usa la otra vía y avisa al momento al Administrador de Facturador, también por la vía que sigue funcionando. Lo que no puede salir espera hasta 24 horas; a la hora avisa a quien lo envió (o a quien avisaría de su fallo, si salió solo), que puede copiar el enlace para mandarlo por su cuenta y cancelar el envío pendiente. Si pasan las 24 horas, el envío queda como fallido y se le avisa.

### Flujo: Un Cliente pide que no le escriban
1. El Cliente lo pide desde un mensaje.
2. El sistema le muestra qué deja de recibir de esa Empresa y qué le seguirá llegando por correo.
3. El Cliente lo confirma y la Empresa lo ve en sus datos.
4. Si él se lo pide a la Empresa, un Usuario lo reactiva; queda registrado quién y cuándo.
- **[Error en paso 3: el Cliente no tiene correo]:** El sistema avisa a quien hace la factura y le deja copiar el enlace.

### Flujo: Se acaba el tope de WhatsApp
1. El sistema avisa al Dueño y al Administrador al 80 % y al agotarse.
2. El sistema sigue enviando por correo.
3. El Dueño compra un Paquete de mensajes y WhatsApp vuelve a funcionar en el momento.
- **[Error en paso 3: el pago falla]:** El sistema no suma mensajes y le deja volver a intentarlo.

### Flujo: Avisar al equipo
1. Un módulo pide avisar a unos Usuarios.
2. El sistema muestra el aviso en su campanita y, si es importante, lo envía también por correo.
- **[Error en paso 2: el correo no llega]:** El aviso sigue en la campanita.

### Flujo: Conectar el número de WhatsApp de la Empresa
1. El Dueño o el Administrador escribe el número.
2. El sistema envía un código a ese teléfono.
3. El Dueño o el Administrador escribe el código y el número queda activo.
- **[Error en paso 3: el código no es correcto]:** El sistema lo dice y deja pedir otro; mientras, los mensajes salen del número de Facturador.
- **[Error después: el número deja de funcionar]:** El sistema envía desde el número de Facturador, con el tope del Plan, y avisa al Dueño y al Administrador.

---

## 5. Arquitectura

Hereda de PROGRAMA.md dónde se usa y las tecnologías ya decididas. Lo propio del módulo:

- **WhatsApp:** solo con el servicio oficial; nunca con programas que manejan un teléfono como si fuera una persona. Vale también para el número de la Empresa.
- **Correo:** con un proveedor externo. Al Cliente le llega con el nombre de la Empresa y una dirección de Facturador; si contesta, le llega a la Empresa (sección 1).
- **Contenido:** el nombre, el logo, los colores y el teléfono de la Empresa salen solos. El mensaje de una factura lleva su número, el total y el enlace. Las Empresas no pueden cambiar los textos en la v1.
- **Por elegir en el plan:** los proveedores de correo y de WhatsApp. Tienen que decir si cada mensaje llegó o falló.

---

## 6. Requisitos No Funcionales

Hereda de PROGRAMA.md el tamaño y la velocidad, T-3, T-12, T-13, T-14, T-16 y T-17. Lo propio del módulo:

- **Velocidad:** un aviso se ve en la campanita en menos de 10 segundos, sin recargar la página. Los mensajes a los Clientes cumplen SC-1.
- **Datos separados (T-3), con su única excepción de este módulo:** la respuesta automática del número de Facturador junta el nombre y el teléfono de las Empresas que han escrito a ese Cliente. Solo la ve él; ninguna Empresa sabe que otra le escribe.
- **Conservación:** los avisos de la campanita, 90 días; los mensajes enviados, 5 años.
- **Registro de cambios (T-12):** quién conecta o quita el número de WhatsApp, quién reactiva a un Cliente y quién cambia el correo al que contestan los Clientes.
- **Idioma y horario:** español, con la hora y los festivos de Colombia.
