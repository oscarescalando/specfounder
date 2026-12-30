---
id: notificaciones
nombre: "Notificaciones"
prioridad: P1
ediciones: [todas]
depende_de: [empresas, registro]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Notificaciones

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Avisa al equipo de cada Empresa dentro de Facturador y por correo, y envía mensajes a los Clientes por correo y WhatsApp.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->
- **enviar un correo**: a la persona que indique el módulo que lo pide; para invitaciones, contraseña olvidada y avisos a los Dueños
- **avisar al equipo**: un aviso en la campanita de Facturador a los Usuarios que se le indiquen; si es importante, también por correo
- **escribir a un Cliente**: factura (por correo y WhatsApp), nota de crédito, recibo de pago, cotización, recordatorio de deuda y pago fallido (por WhatsApp o, si no se puede, por correo), con el teléfono de la Empresa. Si no hay por dónde, lo dice para poder copiar el enlace
- **límites de los mensajes de deuda**: respeta el horario y un recordatorio por semana y Cliente; el aviso de pago fallido espera 15 minutos y no sale si ya pagó. Quien los pide decide cuándo empiezan
- **resultado de un envío**: si llegó o falló por cada vía; lo ve quien lo envió o, si salió solo, quien emitió la factura (o el Dueño y el Administrador, si es solo Vendedor, ya no tiene acceso o son varias facturas; con la Empresa cerrada, los Dueños por correo), y queda 5 años en la lista de mensajes enviados
- **unir Clientes**: clientes le dice qué ficha queda; los mensajes pasan a ella y, si en una se pidió no recibir mensajes, sigue valiendo
- **tope de WhatsApp**: planes le dice qué Plan tiene la Empresa, cuántos mensajes trae y qué Paquetes de mensajes hay comprados; notificaciones los cuenta y aplica el tope

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->
- empresas: **empresa** — el nombre que aparece en cada mensaje
- empresas: **datos para facturar** — el teléfono que va en los mensajes a los Clientes
- empresas: **logo y colores** — para los correos
- empresas: **dirección propia** — para los enlaces
- empresas: **anuncios** — para avisar a los Dueños de lo que le pasa a la Empresa
- empresas: **estado de la Empresa** — cerrada, sus Clientes solo reciben el recibo de pago y el aviso de pago fallido, por correo
- empresas: **petición de datos** — entrega y borra los avisos y mensajes de la Empresa (T-13)
- registro: **guardar un cambio** — conectar o quitar el número de WhatsApp, reactivar a un Cliente y cambiar el correo de respuesta (T-12)

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
- **avisos y mensajes enviados**: a quién, por dónde y si llegó
- **número de WhatsApp de la Empresa**: si tiene uno propio conectado
- **Clientes que pidieron no recibir mensajes**: por Empresa
