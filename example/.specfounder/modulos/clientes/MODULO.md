---
id: clientes
nombre: "Clientes"
prioridad: P1
ediciones: [todas]
depende_de: [usuarios, registro, notificaciones]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Clientes

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Guarda a quién le vende la Empresa y enseña en una ficha sus datos, sus facturas y lo que debe. Pone el límite de lo que cada Cliente puede llevarse fiado.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->
- **cliente**: nombre y teléfono, obligatorios, y, si los tiene, NIT o cédula, correo, dirección y ciudad; se puede crear sin salir de la factura. Para emitir a su nombre o venderle en Fiado, el NIT o la cédula es obligatorio; sin él, facturas ofrece «Consumidor final»
- **Consumidor final**: el Cliente ya creado para vender sin datos; no lleva teléfono, no se edita, archiva, borra ni une con otro, y no lleva Deuda anterior
- **Cliente archivado**: no se le factura hasta recuperarlo, y el Vendedor puede hacerlo desde el aviso de repetido; su deuda se sigue viendo y cobrando
- **condiciones de Fiado**: límite y plazo del Cliente, propios o los generales de la Empresa; van siempre juntos y, si falta alguno, todo Fiado pide autorización. A «Consumidor final» no se le vende en Fiado. Una venta en Fiado que supere el límite, o con una factura o Deuda anterior vencida, no se emite sin autorización de un Dueño: queda en borrador, se avisa a todos los Dueños y vale la primera respuesta, solo para esa venta, ese importe y el día en que se aprueba. Si vende un Dueño, confirma en el momento, sin aviso. facturas lo aplica al emitir y lo registra; pagar en el momento no se frena. Quien no puede ver la deuda ve el freno, no la cifra
- **Deuda anterior**: lo que el Cliente ya debía antes de usar Facturador, con su fecha de pago. facturas la incluye en la deuda pendiente del Cliente, de la que lleva la cuenta; cobros la rebaja ahí al cobrar
- **ficha**: el lugar donde se ven las facturas y la deuda del Cliente; facturas las aporta. Quien solo es Vendedor no ve cuáles están pagadas ni cuánto debe
- **unión de Clientes**: dos fichas pasan a ser una; facturas, cobros y cotizaciones pasan lo suyo a la que queda, sin cambiar lo emitido
- **borrado de un Cliente**: solo si no debe nada, y lo confirma facturas; después se aplica T-16, y se borran también sus borradores y cotizaciones

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->
- usuarios: **perfiles** — quién crea, archiva, borra, ve la deuda y autoriza el Fiado
- registro: **guardar un cambio** — cada cambio, descarga y autorización; y quitar de él los datos de un Cliente borrado (T-16)
- notificaciones: **unir Clientes** — qué ficha queda al unir dos
- notificaciones: **avisar al equipo** — a los Dueños, en la campanita y por correo, cuando un Fiado pide autorización

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
- **Cliente**
- **Condiciones de Fiado** (límite y plazo, generales y de cada Cliente)
- **Deuda anterior** (lo que se apuntó; los pagos son de cobros)
