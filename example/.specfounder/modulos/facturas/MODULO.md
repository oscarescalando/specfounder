---
id: facturas
nombre: "Facturas"
prioridad: P1
ediciones: [todas]
depende_de: [clientes, productos, impuestos, planes, notificaciones, inventario?, ingredientes?, precios-cantidad?]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Facturas

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Emite, numera y corrige las facturas.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
