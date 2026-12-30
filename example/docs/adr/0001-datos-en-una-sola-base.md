# ADR-0001 — Los datos de todas las Empresas van en una sola base de datos, y la propia base impide mezclarlos

- **Estado:** aceptada
- **Afecta a:** todos los módulos

Facturador se vende a muchas Empresas pequeñas y ninguna puede ver datos de otra (CP-4). Cada dato lleva la Empresa a la que pertenece y es la base de datos, no solo el programa, la que impide leer lo de otra: así un error del programa no expone datos ajenos. Excepción: las Cuentas, que son de la persona y sirven para varias Empresas, y los Administradores de Facturador, que no son de ninguna; la base solo deja a cada Empresa leer los datos de sus propios Usuarios. Segunda excepción: la respuesta automática de WhatsApp desde el número de Facturador reúne el nombre y el teléfono de las Empresas que han escrito a un Cliente, y nada más; solo la recibe él. El usuario dejó la elección en manos de la recomendación.

**Descartado:** una base de datos por Empresa — más separación, pero más cara y difícil de mantener y actualizar con muchas Empresas pequeñas.
**Descartado:** separar los datos solo desde el programa — un único descuido bastaría para mostrar datos ajenos.
