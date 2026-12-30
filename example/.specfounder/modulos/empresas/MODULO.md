---
id: empresas
nombre: "Empresas"
prioridad: P1
ediciones: [todas]
depende_de: []                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Empresas

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Registro de cada Empresa, su versión, su dirección propia, su logo y sus colores.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->
- **empresa**: qué Empresa es, su nombre y su versión
- **dirección propia**: la dirección actual de la Empresa; las anteriores llevan a ella mientras la Empresa exista
- **datos para facturar**: el NIT o la cédula, la dirección física, la ciudad y el teléfono de la Empresa, y si falta alguno; si faltan, la factura se guarda como borrador y no se emite
- **logo y colores**: el logo y los dos colores, o los de Facturador si no los ha puesto; para la página de la factura, la factura descargable y los correos
- **acciones solo del Dueño**: cambiar la Versión, cambiar la dirección, descargar todos los datos y cerrar o recuperar la Empresa; el Administrador no puede
- **partes disponibles**: qué partes trae la Versión de la Empresa; las que dejó de traer se consultan, pero no se cambian
- **estado de la Empresa**: activa o cerrada. Cerrada (90 días): solo entra un Dueño, y solo para recuperarla o descargar sus datos; no se cobra el Plan, pero los Clientes ven y pagan sus facturas y el cobro se registra; solo reciben, por correo, el recibo de pago y el aviso de pago fallido, y ningún recordatorio de deuda
- **anuncios**: Empresa registrada, datos para facturar pendientes, correo por confirmar, datos cambiados, dirección cambiada, Versión cambiada, logo o colores cambiados, descarga lista o fallida, Empresa cerrada o recuperada, borrado próximo (30 y 7 días) y Empresa borrada. Usuarios, notificaciones, registro y planes reaccionan a ellos
- **petición de datos**: cada módulo con datos de la Empresa los entrega para la descarga y los borra cuando se le pide; facturas y cobros entregan, además, lo que le deben a la Empresa

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
- **Empresa**
