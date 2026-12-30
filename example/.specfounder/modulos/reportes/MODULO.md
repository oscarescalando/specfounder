---
id: reportes
nombre: "Reportes"
prioridad: P2
ediciones: [todas]
depende_de: [facturas, cobros, compras, gastos, inventario?]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Reportes

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Cómo va el negocio.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
