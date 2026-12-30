# SPEC — Facturador · Usuarios y permisos

> Módulo de Facturador. Lo común (T-n, planes, perfiles, arquitectura) está en PROGRAMA.md y no se repite aquí.

## 1. Visión del Producto

- **Visión:** cada Empresa decide quién entra y qué puede hacer cada persona según su perfil. Quien trabaja en varias Empresas usa la misma Cuenta en todas.
- **Usuario principal:** el Dueño. El Administrador también, menos en lo que es solo del Dueño.
- **Problema que resuelve:** que cada persona vea y haga solo lo que le corresponde, y se sepa quién dio cada permiso.

### Criterios de éxito
- **SC-1:** Una persona nueva entra a trabajar en menos de 3 minutos desde que abre su invitación, sin ayuda.
- **SC-2:** Nadie consigue ver ni hacer algo que su perfil no permite, tampoco con un enlace; se prueba antes de cada publicación.
- **SC-3:** Cuando se le quita el acceso a un Usuario, deja de poder usar el sistema en menos de 1 minuto, aunque lo tenga abierto.

### Fuera de alcance (v1)
- Perfiles a medida de cada Empresa.
- Control de horarios o asistencia.
- Permisos distintos según el local.
- Entrar con Facebook.

### Supuestos
- Se puede conservar en la Empresa el nombre de quien borró su Cuenta; lo confirma un abogado.

## 2. Usuarios y Casos de Uso

Los perfiles y su alcance son los de PROGRAMA.md. En este módulo:

- **Dueño:** da y quita acceso a cualquiera, cambia los perfiles de cualquiera, nombra o quita a otros Dueños. Puede haber varios y todos pueden lo mismo; al último no se le puede quitar el acceso ni el perfil.
- **Administrador:** da y quita acceso y perfiles a Vendedores, Cajeros, Contadores y Meseros; nombra a otro Administrador y puede quitar solo a los que nombró él y a los que estos nombraron a su vez. No nombra ni quita Dueños, ni cambia sus propios perfiles.
- **Contador:** ve la lista de Usuarios y sus perfiles; no cambia nada.
- **Vendedor, Cajero y Mesero:** ven y cambian solo sus propios datos.
- **Administrador de Facturador:** si el único Dueño pierde el acceso a su correo, comprueba con documentos quién es, le cambia el correo y escribe el motivo. Queda registrado, se cierran todas las sesiones de esa Cuenta, deja de valer el Google anterior, se confirma el correo nuevo con un código (se rechaza si ya tiene Cuenta) y se avisa al correo anterior, a los Administradores de la Empresa y a los Dueños de las demás Empresas de esa persona. Cómo se da de alta a este administrador lo define plataforma.
- **Persona sin entrar:** abre su invitación, entra o recupera su acceso; nada más.

Reglas:
- Los permisos de varios perfiles se suman.
- Al nombrar o quitar un Dueño se avisa a todos los Dueños; al nombrar o quitar un Administrador, también.
- Cada persona usa su propia Cuenta, también las de una oficina externa.

## 3. Funcionalidades por Módulo

### Módulo: Entrar y recuperar el acceso — Prioridad: P1
- El Usuario con Cuenta puede entrar con correo y contraseña o con Google. Si el correo es el mismo, es la misma Cuenta.
- La persona nueva puede crear su Cuenta al aceptar una invitación o al registrar su Empresa: pone su nombre y entra con Google, o elige una contraseña y escribe el código que le llega al correo (al registrar una Empresa, abre el enlace de confirmación que describe empresas). Sin ese paso no se acepta la invitación ni se une con Google.
- El Usuario puede cambiar el correo de su Cuenta: se confirma el nuevo con un código, se rechaza si ya tiene Cuenta y deja de valer el Google anterior.
- El Usuario puede cambiar de una de sus Empresas a otra con la misma Cuenta.
- El Usuario que olvida la contraseña puede pedir un enlace a su correo: vale 1 hora y una sola vez. Al poner la nueva se cierran sus demás sesiones.
- El Mesero o el Cajero sin Cuenta puede entrar en un Aparato autorizado: toca su nombre y pone su Número secreto de 4 cifras. En cualquier otro aparato el número no sirve.
- El sistema da un número provisional que se cambia la primera vez que se entra; nadie más puede ver el nuevo. Si se olvida, un Dueño o un Administrador da otro provisional.
- El sistema bloquea ese nombre 15 minutos tras 5 intentos fallidos.
- El sistema vuelve a la lista de nombres tras un tiempo sin uso: 5 minutos por defecto, de 1 a 30 según elija un Dueño o un Administrador; no se puede quitar. El pedido a medias no se pierde.
- El Usuario puede tocar «Cambiar de persona» para dejar el aparato al siguiente.

- La persona puede borrar su Cuenta confirmando con su contraseña o con Google. Pierde el acceso a todas sus Empresas; lo que hizo en ellas sigue a su nombre. Si es el único Dueño de una Empresa, antes tiene que nombrar a otro o cerrarla; si ya está cerrada, se le avisa de que nadie podrá recuperarla.
- El Dueño de una Empresa cerrada puede entrar en ella solo para recuperarla o descargar sus datos; los demás Usuarios no entran.

### Módulo: Invitar y dar de alta — Prioridad: P1
- El Dueño o el Administrador puede invitar a una persona con su correo y sus perfiles; la invitación llega por correo y su enlace se puede copiar.
- El sistema solo acepta la invitación de quien entre con ese correo, durante 7 días. Repetirla renueva la que había.
- El Dueño o el Administrador puede cancelar o repetir una invitación pendiente, con los límites de la sección 2.
- El Dueño o el Administrador puede crear un Mesero o un Cajero solo con su nombre, sin correo. El perfil Mesero solo se ofrece si la Empresa tiene mesas, por su Versión o por un Extra.
- El sistema cuenta en el tope del plan a cada Usuario y a cada invitación pendiente; cancelada o caducada, libera el sitio. Lo comprueba al invitar, al crear a alguien sin correo, al aceptar una invitación y al cambiar un perfil que haga contar a quien no contaba. Si quien invita, crea o cambia el perfil no tiene sitio, al Dueño le ofrece subir de plan o quitar a alguien; al Administrador le dice «Pídeselo al Dueño» y le ofrece quitar solo a quien él puede quitar (sección 2). Un Contador por Empresa no cuenta, si no tiene otro perfil.

### Módulo: Perfiles y accesos — Prioridad: P1
- El Dueño o el Administrador puede cambiar perfiles y quitar accesos, con los límites de la sección 2.
- El sistema aplica el cambio en menos de 1 minuto, aunque la persona tenga el sistema abierto.
- El sistema conserva en la Empresa, con el nombre de quien lo hizo, todo lo de un Usuario al que se le quita el acceso. Su Cuenta no se borra. Para volver necesita una invitación o un alta nuevas.
- El Dueño puede traspasar la Empresa: invita a la persona nueva y, cuando acepta, ella pasa a ser Dueña y él sale en el mismo momento. La invitación de traspaso no gasta tope, así que funciona también en el plan Gratis. Si la persona ya es Usuario de la Empresa, no se la invita de nuevo: se le pide aceptar el traspaso. Si caduca o se cancela, todo sigue igual.
- El sistema pone en pausa a los Meseros si la Empresa deja de tener mesas, y no gastan tope; vuelven con las mesas, si caben. Quien tiene además otro perfil sigue con ese.
- El Mesero o el Cajero con número que pasa a otro perfil recibe una invitación por correo; al aceptarla sigue siendo el mismo Usuario. Hasta entonces, sigue como estaba. Esa invitación no gasta otro sitio.
- El sistema, si al bajar de plan o no pagar sobran Usuarios, deja entrar a los más antiguos, primero los Dueños, hasta que un Dueño elija. El resto queda en pausa, sin borrar nada; cualquier Dueño puede entrar solo para elegir o subir de plan. La elección incluye siempre al menos un Dueño; si eligen varios, vale la última y se avisa a todos los Dueños. Al subir, vuelven los que quepan.

### Módulo: Aparatos y sesiones — Prioridad: P1
- El Usuario con Cuenta puede ver dónde tiene la sesión abierta y cerrarla desde otro aparato.
- El Dueño o el Administrador puede autorizar y desautorizar los aparatos del local, y dejar sin sesión en la Empresa a los Usuarios que maneja. A un Dueño solo lo saca otro Dueño.
- El sistema vuelve a pedir la contraseña o Google para lo delicado: cambiar el correo o la contraseña, nombrar Dueños y cerrar la Empresa.

## 4. Flujos de Usuario

### Flujo: Invitar a alguien
1. El Dueño o el Administrador escribe el correo y elige los perfiles.
2. El sistema envía la invitación y ofrece copiar el enlace.
3. La persona abre el enlace y entra con ese correo. Si no tiene Cuenta, la crea: su nombre y Google, o una contraseña y el código que le llega al correo.
4. El sistema le abre la Empresa con lo que permiten sus perfiles.
- **[Error en paso 1: el plan no admite más Usuarios]:** El sistema lo dice. Al Dueño le ofrece subir de plan o quitar a alguien; al Administrador le dice «Pídeselo al Dueño» y le ofrece quitar a alguien, solo entre quienes él puede quitar. La invitación no se envía.
- **[Error en paso 1: el correo ya es de un Usuario de la Empresa]:** El sistema no invita y abre su ficha para cambiarle los perfiles.
- **[Error en paso 3: ya no cabe en el plan]:** El sistema se lo explica a la persona y avisa en la campanita a quien la invitó y a los Dueños, una sola vez a cada uno aunque quien invitó sea Dueño; la invitación sigue pendiente hasta que caduque o haya sitio.
- **[Error en paso 3: código equivocado o caducado]:** El sistema lo dice y ofrece enviar otro; la invitación sigue pendiente.
- **[Error en paso 3: invitación caducada, cancelada o de otro correo]:** El sistema explica cuál es el problema y a quién pedir otra.

### Flujo: Entrar con Número secreto
1. El Mesero o el Cajero toca su nombre en el Aparato autorizado.
2. El sistema pide las 4 cifras; la primera vez, además, cambiar el número provisional.
3. El Usuario trabaja y toca «Cambiar de persona».
4. El sistema vuelve a la lista de nombres.
- **[Error en paso 2: 5 números equivocados]:** El sistema bloquea ese nombre 15 minutos y lo dice; un Dueño o un Administrador puede dar otro provisional.
- **[Error en paso 1: aparato sin autorizar]:** El sistema no muestra nombres; solo permite entrar con Cuenta.

### Flujo: Quitar el acceso
1. El Dueño o el Administrador elige al Usuario.
2. El sistema avisa si tiene pedidos o una caja abiertos y pide confirmar.
3. El sistema lo deja fuera en menos de 1 minuto y libera su sitio. El pedido sigue en su mesa y lo continúa otro; la caja queda abierta a su nombre hasta que la cierre un Dueño o un Administrador.
- **[Error en paso 2: es el último Dueño]:** El sistema no lo permite y explica que tiene que quedar uno. Si dos Dueños se quitan a la vez, vale el primero.
- **[Error en paso 1: quien lo pide no puede quitarlo]:** El sistema no ofrece la acción y la rechaza si se intenta por un enlace.

### Flujo: Teléfono robado
1. El Usuario entra con su Cuenta desde otro aparato.
2. El sistema muestra dónde tiene la sesión abierta.
3. El Usuario cierra la del teléfono; en menos de 1 minuto deja de funcionar.
- **[Error en paso 1: tampoco puede entrar desde otro aparato]:** El sistema ofrece recuperar la contraseña; además, un Dueño, o un Administrador si es alguien que maneja, puede dejarlo sin sesión en la Empresa.

### Flujo: Contraseña olvidada
1. El Usuario pide el enlace con su correo.
2. El sistema lo envía; vale 1 hora y una sola vez.
3. El Usuario pone la contraseña nueva y el sistema cierra sus demás sesiones.
- **[Error en paso 1: el correo no tiene Cuenta]:** El sistema responde lo mismo que si la tuviera, para no revelar quién usa Facturador.
- **[Error en paso 3: enlace caducado o usado]:** El sistema lo dice y ofrece pedir otro.

Al entrar con Cuenta, tras 10 contraseñas equivocadas seguidas hay que esperar 15 minutos y se envía un correo al titular. También se le escribe cuando se entra desde un aparato nuevo.

## 5. Arquitectura

Hereda la de PROGRAMA.md: navegador, Laravel y una sola base de datos que impide leer lo de otra Empresa (ADR-0001). Lo propio del módulo:

- **Autenticación:** propia, con correo y contraseña; Google como alternativa; Número secreto solo en un Aparato autorizado.
- **Integraciones de terceros:** Google, para entrar; el correo y los avisos en la campanita los envía notificaciones.
- **Si Google falla:** se puede entrar con correo y contraseña, o pedir un enlace para ponerla.
- **Datos:** la Cuenta es de la persona y no pertenece a ninguna Empresa; todo lo demás (Usuarios, perfiles, invitaciones, Aparatos autorizados) pertenece a una Empresa y sigue T-3.

## 6. Requisitos No Funcionales

Hereda el tamaño y la velocidad de PROGRAMA.md, T-3, T-12, T-14 y T-17. Lo propio del módulo:

- **Datos sensibles y protección:** las contraseñas y los Números secretos se guardan de forma que nadie, tampoco Facturador, pueda leerlos.
- **Rapidez del cambio de permisos:** menos de 1 minuto (SC-3).
- **Registro:** altas, invitaciones, cambios de perfil, accesos quitados, aparatos autorizados y sesiones cerradas quedan en el registro de cambios.
