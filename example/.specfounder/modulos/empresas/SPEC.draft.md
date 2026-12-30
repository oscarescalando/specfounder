# SPEC — Facturador · Empresas

> Módulo `empresas`. Hereda PROGRAMA.md (visión, perfiles, políticas T-n): aquí solo va lo propio del módulo.

---

## 1. Visión del Producto

- **Visión:** registra cada Empresa con su Versión y le da su dirección propia, con su logo y sus colores, para que empiece a trabajar enseguida y sus Clientes la reconozcan.
- **Usuario principal:** el Dueño.
- **Problema que resuelve:** una Empresa pequeña necesita empezar a facturar sin ayuda y con un sitio propio, separado del de las demás.

### Alcance
- Registro de la Empresa (T-5), dirección propia (T-4) y cambio de Versión sin perder datos.
- Descarga de todos los datos, cierre de la Empresa y 90 días para volver (T-13).
- Logo y dos colores, principal y secundario. Se ven en lo que recibe el Cliente (página donde ve y paga su factura, factura descargable y correos) y en la pantalla de entrada; en las pantallas de trabajo, solo el logo.
- El logo y los colores son opcionales y no se piden al registrarse. Mientras falten, se ven el nombre de la Empresa y los colores de Facturador.
- Si sobre un color no se lee bien, el sistema ajusta el color del texto.

### Criterios de éxito
- **SC-1:** Registrar una Empresa toma menos de 3 minutos, sin contar la espera del correo de confirmación (parte de CP-1).
- **SC-2:** El 100 % de los registros interrumpidos se puede continuar, sin que la Empresa quede duplicada.
- **SC-3:** Tras cambiar de dirección, la anterior lleva a la nueva el 100 % de las veces mientras la Empresa exista.
- **SC-4:** Poner el logo y los colores toma menos de 2 minutos.
- Además, este módulo contribuye a CP-1 y CP-4.

### Fuera de alcance (v1)
- Que la Empresa use un dominio suyo (T-4).
- Cambiar los textos, el tipo de letra o la distribución de la página.
- Catálogo público y países distintos de Colombia (PROGRAMA.md).
- En otros módulos: usuarios y perfiles; planes, extras y su cobro; panel interno de Facturador.

### Supuestos
- Qué datos hay que conservar por ley al borrar una Empresa: lo confirma el contador (PROGRAMA.md).
- La forma de comunicarse con los demás módulos (sección 5) la aceptó el usuario por recomendación; la revisa el programador antes del plan.

---

## 2. Usuarios y Casos de Uso

- **Persona sin cuenta:** registra una Empresa, confirma su correo y queda como su Dueño.
- **Dueño:** todo en este módulo. Solo un Dueño cambia la Versión y la dirección, descarga todos los datos y cierra la Empresa o la recupera dentro de los 90 días.
- **Administrador:** cambia los datos de la Empresa, el logo y los colores. Según su perfil en PROGRAMA.md, no cambia la Versión ni la dirección, no descarga todos los datos ni cierra o recupera la Empresa.
- **Contador:** en este módulo ve todo y no cambia nada.
- **Vendedor, Cajero y Mesero:** ninguna acción en este módulo.
- **Cliente:** ve la página de su factura con el logo y los colores de la Empresa, sin cuenta (T-15).
- **Administrador de Facturador:** ve la lista de Empresas; entrar a los datos de una exige escribir el motivo y queda registrado (T-2).
- Una persona puede tener varias Empresas con una sola cuenta (T-1).

---

## 3. Funcionalidades por Módulo

### Área: Registro — Prioridad: P1
- La persona puede registrar una Empresa con su nombre y su correo y contraseña, o con Google, y el nombre, el tipo de negocio y la dirección de la Empresa.
- El sistema envía un correo de confirmación y, al confirmarlo, da acceso a la persona como Dueño. Con Google no hace falta confirmarlo.
- El sistema permite continuar un registro interrumpido, sin duplicar la Empresa (T-5).
- Quien ya tiene cuenta puede registrar otra Empresa entrando con ella: solo pone los datos de la Empresa, sin contraseña nueva ni confirmar otra vez el correo (T-1).
- El sistema pide el NIT o la cédula, la dirección física, la ciudad y el teléfono antes de la primera factura, no al registrarse. Mientras falten, la factura se puede guardar como borrador, pero no emitir; si quien factura no puede ponerlos (Vendedor, Cajero), el sistema avisa al Dueño y al Administrador.

### Área: Dirección propia — Prioridad: P1
- La persona puede elegir la dirección al registrarse, si está libre (T-4).
- El Dueño puede cambiarla; la anterior lleva automáticamente a la nueva mientras la Empresa exista, también en los enlaces de las facturas ya enviadas.
- El sistema nunca da a otra Empresa una dirección ya usada, ni siquiera después de borrar la Empresa que la tuvo.

### Área: Datos y Versión — Prioridad: P1
- El Dueño y el Administrador pueden cambiar los datos de la Empresa.
- El Dueño puede cambiar la Versión. Antes de confirmar, el sistema le muestra qué partes dejará de usar.
- El sistema guarda los datos de las partes que la nueva Versión no trae: se consultan, no se cambian. Vuelven a funcionar donde estaban si la Empresa regresa a la Versión anterior o contrata esa parte como Extra.

### Área: Logo y colores — Prioridad: P2
- El Dueño y el Administrador pueden poner, cambiar o quitar el logo y los dos colores.
- El sistema los aplica donde dice la sección 1; mientras falten, usa el nombre de la Empresa y los colores de Facturador.
- El sistema ajusta el color del texto si no se lee bien.

### Área: Descarga y cierre — Prioridad: P2
- El Dueño puede pedir todos los datos: un archivo con tablas de Excel y las facturas en PDF. El sistema lo prepara y le avisa en la campanita y por correo.
- El Dueño puede cerrar la Empresa y recuperarla durante 90 días (T-13).
- Durante esos 90 días: solo entra un Dueño, cualquiera de ellos, y solo para descargar los datos o recuperar la Empresa; no se cobra el Plan; la dirección queda reservada; los Clientes siguen viendo y pagando sus facturas con su enlace, y cada pago queda registrado; solo reciben, por correo, el recibo de pago y el aviso de pago fallido, y ningún recordatorio de deuda.
- Pasados los 90 días, el sistema borra todo, menos lo que la ley obligue a conservar. Las Cuentas no se borran: son de cada persona (T-3).

Todo cambio de configuración queda en el registro de cambios (T-12).

---

## 4. Flujos de Usuario

### Flujo: Registrar una Empresa
1. La persona escribe sus datos, los de la Empresa y la dirección que quiere.
2. El sistema comprueba que la dirección esté libre, la aparta 7 días y envía el correo de confirmación.
3. La persona abre el enlace del correo (válido 24 horas) y entra como Dueño.
- **[Error en paso 2]** Dirección ocupada: el sistema lo dice y pide otra.
- **[Error en paso 3]** El correo no llega o el enlace venció: la persona pide otro o corrige el correo.
- **[Se registra con Google]** Queda como Dueño en el paso 2, sin el paso 3.
- **[Ya tiene cuenta]** Entra con ella en el paso 1, pone solo los datos de la Empresa y, si la dirección está libre, queda como su Dueño sin el paso 3.
- **[Interrumpido]** Al volver, continúa donde iba, sin duplicar la Empresa. Pasados 7 días la dirección se libera; si otra Empresa la tomó, elige otra.

### Flujo: Cambiar la dirección (Dueño)
1. El Dueño escribe la nueva dirección y el sistema comprueba que esté libre.
2. El Dueño confirma con su contraseña o con Google.
3. El sistema activa la nueva, hace que la anterior lleve a ella mientras la Empresa exista y avisa a todos los Dueños por correo.
- **[Error en paso 1]** Dirección ocupada: pide otra; la actual sigue igual.
- **[Error en paso 2]** No se confirma que es él: no cambia nada.

### Flujo: Cambiar la Versión (Dueño)
1. El Dueño elige la Versión y el sistema le muestra qué partes dejará de usar.
2. El Dueño confirma con su contraseña o con Google.
3. El sistema aplica la Versión, deja en consulta los datos de esas partes y avisa a todos los Dueños por correo.
- **[Error en paso 2]** No se confirma que es él: no cambia nada.

### Flujo: Descargar todos los datos (Dueño)
1. El Dueño pide la descarga y confirma con su contraseña o con Google.
2. El sistema prepara el archivo y le avisa en la campanita y por correo.
3. El Dueño entra con su cuenta y lo descarga; está disponible 7 días.
- **[Error en paso 1]** No se confirma que es él: no se prepara nada.
- **[Error en paso 2]** El sistema reintenta; si sigue fallando, avisa al Dueño, en la campanita y por correo, y al Administrador de Facturador.
- **[Error en paso 3]** Pasaron los 7 días: el Dueño la pide de nuevo.

### Flujo: Cerrar la Empresa y volver (Dueño)
1. El Dueño pide cerrar la Empresa. El sistema le explica qué pasa durante los 90 días, le muestra cuánto le deben y le ofrece descargar sus datos.
2. El Dueño confirma con su contraseña o con Google; la Empresa queda cerrada y todos los Dueños reciben un correo.
3. El sistema avisa a todos los Dueños por correo 30 días y 7 días antes del borrado.
4. Si un Dueño la recupera dentro del plazo, la Empresa vuelve a funcionar como estaba. Si no, a los 90 días se borra todo, menos lo que la ley obligue a conservar, y los enlaces de las facturas dejan de funcionar, también los de las que sigan sin pagar.
- **[Error en paso 2]** No se confirma que es él: la Empresa sigue abierta.
- **[El único Dueño borra su Cuenta durante los 90 días]** El sistema le avisa antes de que ya nadie podrá recuperar la Empresa ni descargar sus datos; el borrado sigue en su fecha.

---

## 5. Arquitectura

Hereda PROGRAMA.md § Arquitectura y ADR-0001. Propio de este módulo:

- **Sin dependencias:** Empresas anuncia lo que pasa y los demás módulos reaccionan. Usuarios crea la cuenta del Dueño y vuelve a comprobar quién es (contraseña o Google) en las acciones delicadas; notificaciones envía los correos y los avisos de la campanita; registro anota los cambios.
- **Datos de otros módulos:** para la descarga y el cierre, cada módulo entrega los suyos cuando Empresas los pide (incluido lo que le deben a la Empresa).
- **En segundo plano:** preparar la descarga y borrar los datos a los 90 días.

---

## 6. Requisitos No Funcionales

Hereda de PROGRAMA.md el tamaño y la velocidad (§ Arquitectura), los datos separados (T-3, CP-4), el registro de cambios (T-12) y las copias y avisos (T-14). Propio de este módulo:

- **Dirección:** de 3 a 30 caracteres; letras sin tildes ni ñ, números y guiones, sin espacios. El sistema propone una a partir del nombre de la Empresa. Los nombres de Facturador (admin, soporte, pagos y similares) están reservados. Una dirección usada por una Empresa registrada no se da a otra, tampoco tras el borrado; solo se libera la que se apartó en un registro sin terminar.
- **Logo:** PNG o JPG de hasta 2 MB; el sistema ajusta el tamaño. Si el archivo no sirve, explica por qué y deja el logo que había.
- **Descarga:** lista en menos de 1 hora en el 95 % de los casos; una a la vez por Empresa.
- **Borrado:** a los 90 días del cierre se borra todo, también el registro de cambios, salvo lo que la ley obligue a conservar; de las copias de seguridad desaparece como mucho 30 días después (T-13, T-14). Las Cuentas no se borran (T-3).
- **Idioma y conexión:** solo español; necesita conexión a internet.
