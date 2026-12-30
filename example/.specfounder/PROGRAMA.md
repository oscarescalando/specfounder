---
programa: "Facturador"
---

# Programa — Facturador

<!-- Lo que vale para TODOS los módulos. Un módulo lo hereda y no lo vuelve a preguntar.
     Se carga en cada sesión de módulo: mantenlo ≤ 150 líneas. El detalle va en el SPEC de cada módulo. -->

## Visión
Una tienda, un restaurante, un distribuidor y un profesional que cobra por horas facturan todos, pero no trabajan igual. Facturador existe para que cada pequeña empresa lleve su gestión completa en un sistema que ya viene preparado para su tipo de negocio, sin pagar ni aprender lo que no usa, y donde todo queda registrado: siempre se sabe quién hizo qué y cuándo.

Lo que lo distingue es que es un solo sistema con cuatro versiones: Comercio, Servicios, Restaurantes y Distribuidores. Al registrarse, cada empresa recibe su propia dirección, donde su equipo trabaja y donde quienes le compran ven y pagan sus facturas.

## Criterios de éxito
<!-- CP-n = criterio del programa. Los SC-n son de cada módulo. -->
- **CP-1:** Una empresa nueva emite su primera factura en menos de 15 minutos desde que se registra, sin ayuda.
- **CP-2:** Hacer una factura de 3 productos toma menos de 1 minuto.
- **CP-3:** El 100 % de las acciones sobre dinero y permisos muestra quién las hizo y cuándo.
- **CP-4:** Ninguna empresa puede ver datos de otra; se comprueba con pruebas antes de cada publicación.

## Fuera de alcance
- Catálogo público.
- Contabilidad completa (libros y balances).
- Nómina.
- Aplicación para instalar en el móvil: se usa desde el navegador, también en el teléfono.
- Países distintos de Colombia.
- Ventas en dólares: después de la primera versión.
- Registro de horas y proyectos en Servicios: después de la primera versión.

## Supuestos sin validar
- México podría ser el segundo país; no está decidido (lo confirma el usuario).
- Las reglas de factura electrónica en Colombia (DIAN) condicionan facturas, impuestos y numeración; hay que confirmarlas con un contador o un proveedor autorizado. En particular, los rangos de numeración que autoriza la DIAN (T-11).
- Plazos de conservación: 5 años para el registro de cambios (T-12) y lo que haya que guardar de una Empresa que se va (T-13); los confirma el contador.
- Qué exige la ley de protección de datos personales al guardar los de un Cliente; lo confirma un abogado o el contador.
- Qué datos de un Cliente borrado hay que conservar y cuánto tiempo (T-16); lo confirma el contador.
- 200 Empresas el primer año es una cifra de partida, no una previsión.
- Cuánto cobra el proveedor autorizado por la DIAN; si es por factura, el plan Gratis tiene un costo.

## Ediciones
<!-- La primera columna es el nombre que usan los módulos en `ediciones`. -->
| Edición | Para quién | Qué la distingue |
|---|---|---|
| Comercio | Tiendas | Inventario, caja, cotizaciones y precios según la cantidad |
| Servicios | Quienes cobran por horas o proyectos | Cotizaciones; sin inventario ni caja |
| Restaurantes | Restaurantes | Mesas, caja e inventario de ingredientes |
| Distribuidores | Quienes venden al mayor | Inventario, caja, cotizaciones y precios según la cantidad |

- **Todas traen:** clientes, productos (en Servicios, lo que cobra), facturas, cobros, compras, proveedores, gastos, usuarios y permisos, reportes, impuestos, planes y notificaciones.
- **Cambiar de versión:** en cualquier momento, sin perder datos.
- **Extras:** una Empresa puede añadir a su versión partes de otra, pagándolas aparte. Ejemplo: una tienda en Comercio que pone un café añade mesas e inventario de ingredientes.

## Planes
| Plan | Edición | Límites | Al superar el límite |
|---|---|---|---|
| Gratis | Todas | 1 usuario · 20 facturas al mes · sin caducidad | T-6 |
| Básico | Todas | 5 usuarios · 300 facturas al mes | T-6 |
| Pro | Todas | 20 usuarios · 3.000 facturas al mes | T-6 |

Todos los planes traen la versión completa: solo cambian los límites, con una excepción: en Gratis no hay WhatsApp, tampoco con número propio, y los mensajes a los Clientes van solo por correo. Con el número de Facturador, Básico incluye 300 WhatsApp al mes y Pro 1.500; al llegar al tope, los mensajes salen por correo, y el Dueño puede comprar Paquetes de mensajes (T-8). Con el número propio de la Empresa, en Básico y Pro, no hay tope y paga ella; si baja a Gratis, queda en pausa. Las cifras son de partida; los precios están por definir. Los extras solo se contratan en Básico y Pro. En todos los planes, un Contador por Empresa no gasta tope de usuarios; los demás, y quien tenga además otro perfil, sí. Los Meseros de una Empresa que deja de tener mesas quedan en pausa y no gastan tope.

## Perfiles de usuario
<!-- El primero es el usuario principal. -->
| Perfil | Alcance | Puede |
|---|---|---|
| Dueño | Su Empresa | Todo, incluido el plan que paga. Puede haber varios, todos iguales; mientras la Empresa esté activa, siempre queda al menos uno. Puede traspasar la Empresa: al aceptar la persona nueva, ella pasa a ser Dueña y él sale |
| Administrador | Su Empresa | Todo, menos lo que es solo del Dueño: el Plan, comprar Paquetes de mensajes, la Versión, la dirección, descargar todos los datos, cerrar o recuperar la Empresa, nombrar o quitar Dueños, quitar a un Administrador que no nombró él ni nadie a quien él nombró, borrar Clientes, descargar su lista, apuntar su deuda anterior, y poner los límites y plazos de fiado o autorizar que se pasen |
| Vendedor | Su Empresa | Cotizaciones y facturas; crea Clientes y corrige sus datos y recupera uno archivado al atenderlo. Ve si un Cliente debe o no; nunca se le muestra cuánto |
| Cajero | Su Empresa | Cobros y caja; emite la factura al cobrar; crea Clientes, corrige sus datos, los archiva y recupera, y ve cuánto deben |
| Contador | Su Empresa | Ve todo y puede reenviar a un Cliente una factura ya emitida, solo al correo o teléfono que ese Cliente tiene guardado; no cambia nada más |
| Mesero | Su Empresa (Restaurantes, o con el extra de mesas) | Ve las mesas, toma y cambia pedidos y pide la cuenta. No cobra, no factura ni ve reportes |
| Administrador de Facturador | La plataforma; no pertenece a ninguna Empresa | Ve la lista de Empresas, su plan y sus pagos. Si el único Dueño pierde el acceso a su correo, comprueba quién es y se lo cambia, con motivo y registrado; se cierran sus sesiones y se avisa a sus demás Empresas |

Una persona puede tener varios perfiles en la misma Empresa (en un restaurante pequeño, Mesero y Cajero). Sus permisos se suman: quien es Vendedor y Cajero ve cuánto debe un Cliente. Las Empresas no pueden crear perfiles propios al empezar.

## Políticas transversales
<!-- Una línea por política, con id T-n. Un módulo solo escribe sus excepciones. -->
- **T-1 · Una persona, varias Empresas:** cada persona tiene una sola cuenta, con acceso y uno o varios perfiles propios en cada Empresa. El correo de la Cuenta se confirma al crearla y al cambiarlo. Excepción: un Mesero o un Cajero puede entrar sin Cuenta, con su número secreto y solo en un aparato autorizado; trabaja solo en esa Empresa. Una persona puede borrar su Cuenta: pierde el acceso a todas sus Empresas y lo que hizo sigue a su nombre; si es el único Dueño de una, antes nombra a otro o la cierra. Si ya está cerrada, puede borrarla, y se le avisa de que nadie podrá recuperar la Empresa.
- **T-2 · Acceso de soporte:** el Administrador de Facturador solo entra a los datos de una Empresa escribiendo el motivo, y ese acceso queda registrado. Solo mira, no cambia nada; la única excepción es el correo del único Dueño que se quedó sin acceso.
- **T-3 · Datos separados:** todo dato pertenece a una Empresa y la base de datos impide leerlo desde otra (ADR-0001). Excepción: las Cuentas son de la persona y los Administradores de Facturador no son de ninguna Empresa; cada Empresa solo ve los datos de sus propios Usuarios. Otra excepción: la respuesta automática de WhatsApp desde el número de Facturador dice al Cliente el nombre y el teléfono de las Empresas que le han escrito; solo la ve él y ninguna Empresa sabe de las otras.
- **T-4 · Dirección propia:** cada Empresa tiene `nombre.<dominio de Facturador>`. Elige el nombre al registrarse, si está libre, y puede cambiarlo; la dirección anterior lleva a la nueva mientras la Empresa exista, y una dirección usada nunca se da a otra Empresa. Usar un dominio suyo queda para más adelante, en un plan alto.
- **T-5 · Registro de una Empresa:** datos, tipo de negocio y dirección, confirmar el correo (con Google no hace falta) y entrar. Si algo falla a medias, continúa donde iba, sin quedar registrada dos veces.
- **T-6 · Límites del plan:** se avisa al 80 %. Al pasar el tope de facturas, la Empresa sigue facturando y recibe avisos; si se pasa dos meses seguidos, tiene que subir de plan, y el cambio se aplica al instante. Si no sube, se le avisa 15 días antes y desde el tercer mes factura solo hasta su tope mensual. Excepciones: quien cayó a Gratis por no pagar tiene el tope desde el primer día; Pro no se bloquea, se acuerda un plan a medida. En el tope de usuarios no se puede añadir otro.
- **T-7 · Impago o bajada de plan:** si no paga, 7 días de uso normal con avisos y después pasa a Gratis. No se borra nada; si sobran usuarios, el Dueño elige quiénes siguen entrando y, mientras no elija, siguen los más antiguos, primero los Dueños, y el resto queda en pausa; los extras se apagan y sus datos se pueden consultar. Al bajar de plan, igual con los límites del nuevo.
- **T-8 · Cobro de planes y extras:** automático, en un solo cobro mensual o anual (con descuento), con tarjeta o PSE. Excepción: el Paquete de mensajes (Básico y Pro) lo compra el Dueño cuando quiere, nunca se compra solo, y se paga una vez, en el momento; vence al año. Facturador no guarda datos de tarjetas.
- **T-9 · Todo o nada:** estas operaciones se completan enteras o no ocurren, y un doble clic o un reintento cuenta una sola vez. Facturar: número, inventario (si lo hay) y deuda del Cliente. Cobrar: pago, deuda y caja (si la hay). Comprar: inventario (si lo hay) y deuda con el proveedor.
- **T-10 · Lo emitido no se toca:** las facturas emitidas y los cobros no se cambian ni se borran. Una factura se corrige con una nota de crédito; un cobro se anula y queda registrado quién lo hizo. Los borradores y las cotizaciones sí se editan.
- **T-11 · Numeración y moneda:** cada Empresa tiene su numeración de facturas seguida, sin saltos, con prefijo opcional por local o por caja. Importes en pesos colombianos; cada factura y cada cobro guardan su moneda desde el principio.
- **T-12 · Registro de cambios:** todo cambio en dinero, inventario, Clientes, usuarios, permisos y configuración guarda quién, cuándo, qué había antes y qué hay después. Nadie puede modificarlo, con una sola excepción: al borrar un Cliente se quitan sus datos (T-16). Se conserva 5 años mientras la Empresa exista. Lo ven el Dueño y el Contador completo, y el Administrador sin lo que hizo el Dueño.
- **T-13 · Datos de una Empresa que se va:** el Dueño puede descargar todos sus datos cuando quiera; cada módulo entrega los suyos para esa descarga y los borra cuando toque. Si cierra la Empresa, tiene 90 días para volver; después se borra todo, también su registro de cambios, menos lo que la ley obligue a conservar.
- **T-14 · Avisos de fallos y copias:** el Administrador de Facturador recibe un aviso inmediato si una Empresa no puede entrar, facturar o cobrar, con el nombre de la Empresa, y si el correo o WhatsApp se cae para todas; ese último le llega por la vía que siga funcionando. Copia de seguridad diaria de todos los datos; los de una Empresa o un Cliente borrados desaparecen de las copias como mucho 30 días después.
- **T-15 · El Cliente ve y paga sin cuenta:** recibe un enlace privado a su factura por correo y, en Básico y Pro, también por WhatsApp. El pago va directo a la Empresa, que conecta su propio servicio de pagos; nunca pasa por Facturador.
- **T-16 · Borrar los datos de un Cliente:** cuando el Dueño borra un Cliente, cada módulo que tenga datos suyos los quita, menos lo que la ley obligue a conservar (facturas emitidas, notas de crédito y cobros). Sus borradores y cotizaciones se borran enteros. El registro de cambios conserva quién lo borró y cuándo, sin datos del Cliente. No se puede borrar mientras deba dinero.
- **T-17 · Permisos en cada acción:** cada módulo comprueba el perfil de quien usa el sistema antes de cada acción: si no puede hacerla, no se la ofrece y la rechaza aunque llegue por un enlace. Se exceptúa lo que se hace sin haber entrado: la factura por enlace (T-15) y abrir una invitación. El módulo usuarios da a todos, sin declararlo como dependencia: quién es y qué puede, volver a comprobarlo antes de algo delicado, el nombre de quien hizo algo, quiénes son los Dueños y Administradores de una Empresa y crear la Cuenta.

## Arquitectura
<!-- Solo lo que comparten todos los módulos; las decisiones difíciles de revertir, además, en adr/. -->
- **Dónde se usa:** desde el navegador, también en el teléfono
- **Tecnologías ya decididas:** Laravel, que usa el programador que lo construirá. Lo demás, en el plan
- **Tamaño del primer año:** 200 Empresas y 300 personas trabajando a la vez, con pantallas que cargan en menos de 2 segundos
- **Servicios externos:** servicio de pagos para cobrar planes y extras; proveedor autorizado por la DIAN para la factura electrónica, desde la primera versión; correo y WhatsApp para las notificaciones. Google, para entrar con su cuenta de Google. Los proveedores concretos, por elegir

## Módulos
<!-- modulos:inicio — generado por programa.py indice; no lo edites a mano -->
| Módulo | Nombre | Prioridad | Estado | Ediciones | Depende de |
|---|---|---|---|---|---|
| empresas | Empresas | P1 | especificado | todas | — |
| impuestos | Impuestos | P1 | pendiente | todas | empresas |
| registro | Registro de cambios | P1 | pendiente | todas | empresas |
| notificaciones | Notificaciones | P1 | especificado | todas | empresas, registro |
| usuarios | Usuarios y permisos | P1 | especificado | todas | empresas, registro, notificaciones |
| caja | Caja | P1 | pendiente | Comercio, Restaurantes, Distribuidores | usuarios |
| clientes | Clientes | P1 | especificado | todas | usuarios, registro, notificaciones |
| planes | Planes | P1 | pendiente | todas | empresas, usuarios, notificaciones |
| productos | Productos | P1 | pendiente | todas | usuarios |
| proveedores | Proveedores | P1 | pendiente | todas | usuarios |
| compras | Compras | P1 | pendiente | todas | proveedores, productos |
| gastos | Gastos | P2 | pendiente | todas | proveedores, caja? |
| plataforma | Administración de Facturador | P2 | pendiente | todas | empresas, planes, registro, usuarios |
| precios-cantidad | Precios por cantidad | P2 | pendiente | Comercio, Distribuidores | productos |
| inventario | Inventario | P1 | pendiente | Comercio, Distribuidores | productos, compras |
| ingredientes | Ingredientes | P2 | pendiente | Restaurantes | productos, compras |
| facturas | Facturas | P1 | pendiente | todas | clientes, productos, impuestos, planes, notificaciones, inventario?, ingredientes?, precios-cantidad? |
| importacion | Importación | P2 | pendiente | todas | clientes, productos, inventario? |
| cobros | Cobros | P1 | pendiente | todas | clientes, facturas, notificaciones, caja? |
| factura-electronica | Factura electrónica | P1 | pendiente | todas | facturas, impuestos |
| cotizaciones | Cotizaciones | P2 | pendiente | Comercio, Servicios, Distribuidores | clientes, productos, facturas |
| horas-proyectos | Horas y proyectos | P3 | pendiente | Servicios | clientes, facturas |
| mesas | Mesas | P2 | pendiente | Restaurantes | productos, facturas, cobros, usuarios |
| reportes | Reportes | P2 | pendiente | todas | facturas, cobros, compras, gastos, inventario? |
<!-- modulos:fin -->
