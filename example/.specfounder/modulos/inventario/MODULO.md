---
id: inventario
nombre: "Inventario"
prioridad: P1
ediciones: [Comercio, Distribuidores]
depende_de: [productos, compras]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Inventario

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Existencias: entran con las compras y salen con las ventas.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
