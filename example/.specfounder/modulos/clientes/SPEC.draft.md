# SPEC — Facturador · Clientes

> Especificación neutral del módulo. Hereda PROGRAMA.md; aquí solo va lo propio del módulo.

---

## 1. Visión del Producto

- **Visión:** Reúne a quién le vende la Empresa. En la ficha de cada Cliente están sus datos, sus facturas y lo que debe (según el perfil, ver §2), para responder en un solo lugar «¿cuánto me debe?».
- **Usuario principal:** el Dueño (heredado del programa).
- **Problema que resuelve:** saber quién es cada Cliente y cuánto debe sin buscarlo en varios sitios, y no frenar la venta cuando es nuevo o no da sus datos.

### Criterios de éxito
- **SC-1:** Crear un Cliente nuevo mientras se hace una factura, sin salir de ella, toma menos de 30 segundos.
- **SC-2:** Encontrar un Cliente entre 5.000 toma menos de 5 segundos.
- **SC-3:** En una misma Empresa nunca hay dos Clientes con el mismo NIT o cédula.
- **SC-4:** Ninguna venta en Fiado se pasa del límite o del plazo sin una autorización del Dueño registrada.

### Fuera de alcance (v1)
- Seguimiento de ventas: llamadas, visitas y posibles compradores.
- Puntos o premios por comprar.
- Envío de promociones a muchos Clientes a la vez.
- Cargar una lista de Clientes existente: lo hace el módulo Importación.

### Supuestos
- En qué casos se puede facturar a «Consumidor final»: lo confirma el contador.
- Qué datos exige la factura electrónica a nombre de un Cliente: lo confirma el contador.
- Qué exige la ley de protección de datos personales: lo confirma un abogado o el contador.

---

## 2. Usuarios y Casos de Uso

Lo que sigue es lo que da cada perfil por sí solo; con varios, los permisos se suman: quien es Vendedor y Cajero ve cuánto debe un Cliente y puede archivarlo.

- **Dueño:** todo en Clientes. Puede haber varios, todos iguales; solo un Dueño borra un Cliente (T-16), pone sus Condiciones de Fiado, apunta su Deuda anterior, descarga la lista y autoriza una venta que se pasa.
- **Administrador:** crea Clientes, corrige sus datos, los archiva y los recupera. Ve cuánto deben. No borra, no descarga la lista, no apunta Deuda anterior ni cambia las Condiciones de Fiado.
- **Vendedor:** crea Clientes y corrige sus datos. Ve todos los de la Empresa y si deben o no; si no tiene otro perfil que lo permita, no se le muestra la cifra, aunque a veces pueda deducirla de las facturas. Recupera un Cliente archivado solo desde el aviso de repetido, al atenderlo. No archiva ni borra.
- **Cajero:** crea Clientes, corrige sus datos, los archiva y los recupera. Ve cuánto deben. No borra.
- **Contador:** ve todo y puede reenviar a un Cliente una factura ya emitida, solo al correo o teléfono que ese Cliente tiene guardado; no cambia nada más, tampoco esos datos.
- **Mesero:** no entra a Clientes.
- **Administrador de Facturador:** solo con motivo escrito, y queda registrado (T-2).
- **El propio Cliente:** no tiene cuenta; ve y paga su factura con un enlace privado (T-15).

---

## 3. Funcionalidades por Módulo

### Área: Clientes — Prioridad: P1
- El usuario puede crear un Cliente desde su lista o sin salir de la factura. Obligatorios: nombre y teléfono. Opcionales: NIT o cédula, correo, dirección, ciudad y notas.
- El NIT o la cédula es obligatorio para hacer una factura a nombre del Cliente y para venderle en Fiado; no se repite en la misma Empresa. Sin él, se le vende como «Consumidor final», pagando en el momento.
- El sistema avisa si el teléfono ya lo tiene otro Cliente y enseña el que existe; deja crear el nuevo.
- El usuario puede buscar un Cliente y abrir su ficha: datos, facturas y deuda. Quien solo es Vendedor ve las facturas y su valor, sin cuáles están pagadas, y solo «Debe» o «Al día».
- Cada Empresa tiene ya creado el Cliente «Consumidor final», sin datos personales; es la única excepción al teléfono obligatorio. No se edita, archiva, borra ni une con otro, y no lleva Deuda anterior.
- El usuario puede marcar en la ficha que el Cliente autorizó guardar sus datos; el sistema guarda la fecha. Sin marcar, la ficha lo recuerda y la venta no se frena.
- El Dueño puede descargar la lista de Clientes en un archivo; cada descarga queda registrada. Nadie más puede.
- El sistema registra todo cambio en un Cliente (T-12).

### Área: Archivar y borrar — Prioridad: P1
- El Dueño, el Administrador y el Cajero pueden archivar y recuperar un Cliente; el Vendedor, solo recuperarlo desde el aviso de repetido. Archivado, no aparece al facturar; su deuda sigue en la lista de quienes deben y se puede pagar.
- El Dueño puede borrar un Cliente que no deba nada (T-16). Se borran también sus borradores y cotizaciones, y no se puede deshacer.

### Área: Fiado — Prioridad: P1
- El Dueño puede poner un límite y un plazo de Fiado generales, que valen para todos los Clientes, y otros distintos a quien quiera. Nadie más puede. Límite y plazo se ponen siempre juntos; si falta alguno, todo Fiado pide autorización.
- El Dueño puede apuntar la Deuda anterior de cada Cliente, con su fecha de pago; cuenta para el límite, frena el Fiado si se pasa la fecha y se cobra como cualquier otra deuda. Nadie más puede.
- A «Consumidor final» no se le vende en Fiado.
- El sistema no deja emitir una venta en Fiado si supera el límite o si el Cliente tiene una factura o una Deuda anterior vencida. Si paga en el momento, la venta se hace siempre.
- La venta frenada queda en borrador y a todos los Dueños les llega un aviso, en la campanita y por correo, con quién la pide, el Cliente y el importe. Cualquiera aprueba o rechaza desde el teléfono y vale la primera respuesta; los demás ven quién respondió. La aprobación vale solo para esa venta, con ese importe y hasta el final del día en que aprueba, y queda registrado.
- Si quien vende es el Dueño, el sistema le enseña el motivo, él confirma en el momento y queda registrado, sin aviso.
- Quien no puede ver la deuda ve que la venta está frenada, sin la cifra.

### Área: Unir repetidos — Prioridad: P3
- El Dueño o el Administrador pueden unir dos fichas en una, con las facturas y la deuda de ambas. Las facturas emitidas no cambian. Los mensajes enviados pasan a la ficha que queda y, si en una se pidió no recibir mensajes, sigue valiendo. Si difieren en el NIT, la cédula o las Condiciones de Fiado, solo el Dueño decide cuál queda.

---

## 4. Flujos de Usuario

### Flujo: Crear un Cliente desde la factura
1. El usuario escribe el nombre y el teléfono.
2. El sistema crea el Cliente y la factura sigue donde iba.
3. Al emitirla a su nombre, el sistema pide el NIT o la cédula si aún no lo tiene.
- **[Error en paso 1: Teléfono repetido]:** El sistema enseña el Cliente que ya lo tiene; el usuario lo elige o crea el nuevo.
- **[Error en paso 1: NIT o cédula repetido]:** El sistema enseña el Cliente que ya lo tiene y no deja crear otro.
- **[Error en paso 1: El Cliente que ya existe está archivado]:** El sistema lo dice y ofrece recuperarlo ahí mismo, también al Vendedor; queda registrado.
- **[Error en paso 3: El Cliente no da su NIT o cédula]:** El sistema ofrece seguir como «Consumidor final», pagando en el momento.
- **[Error en paso 1: Falta el nombre o el teléfono]:** El sistema señala el dato que falta y conserva lo escrito.

### Flujo: Vender en Fiado
1. El usuario emite la factura en Fiado.
2. El sistema comprueba que el Cliente tiene NIT o cédula, su límite, con la Deuda anterior incluida, y si algo está vencido.
3. Si cumple, la factura se emite.
- **[Error en paso 2: Se pasa del límite, tiene algo vencido o le falta límite o plazo]:** La factura queda en borrador y a todos los Dueños les llega un aviso, en la campanita y por correo, con quién la pide, el Cliente y el importe.
- **[Error en paso 2: No tiene NIT ni cédula]:** El sistema lo pide; sin él no hay Fiado, solo pagar en el momento.
- **[Vende el propio Dueño]:** El sistema le enseña el motivo; él confirma en el momento y queda registrado.
- **[Un Dueño aprueba]:** La venta se puede emitir hasta el final del día en que aprueba; si cambia el importe, hay que pedirlo otra vez.
- **[Un Dueño rechaza, o ninguno contesta]:** El borrador se conserva; el Cliente puede pagar en el momento. Si la autorización caducó, se pide otra.
- **[Error en paso 2: Dos ventas del mismo Cliente a la vez]:** El sistema las comprueba una detrás de otra; la segunda ya cuenta la primera.

### Flujo: Borrar un Cliente
1. El Dueño pide borrar un Cliente.
2. El sistema avisa de que no se puede deshacer y de que se borran también sus borradores y cotizaciones, y ofrece archivarlo.
3. El Dueño escribe el nombre del Cliente para confirmar.
4. El sistema quita sus datos de todas las partes, según T-16.
- **[Error en paso 1: Debe dinero]:** El sistema dice cuánto y no lo borra; ofrece archivarlo.
- **[Error en paso 3: El nombre no coincide]:** El sistema no borra nada.

---

## 5. Arquitectura

Hereda la del programa, sin excepciones: navegador, también en el teléfono; Laravel; una sola base con los datos separados por Empresa (T-3, ADR-0001). No usa servicios externos propios: el aviso a los Dueños lo envía el módulo Notificaciones.

---

## 6. Requisitos No Funcionales

- **Tamaño:** preparado para 5.000 Clientes en cada Empresa, sin tope en ningún Plan.
- **Tiempos de respuesta:** los del programa (menos de 2 segundos por pantalla) y SC-2.
- **Datos personales:** autorización del Cliente con fecha; borrado según T-16; descarga de la lista, solo el Dueño.
- **Registro:** cambios, archivados, uniones, borrados, descargas y autorizaciones de Fiado (T-12).
- **Copias:** las del programa (T-14).
