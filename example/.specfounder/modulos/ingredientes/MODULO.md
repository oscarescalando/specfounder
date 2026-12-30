---
id: ingredientes
nombre: "Ingredientes"
prioridad: P2
ediciones: [Restaurantes]
depende_de: [productos, compras]                 # `id?` = opcional: se usa solo si la edición incluye ese módulo
---

# Ingredientes

<!-- Contrato público del módulo: lo único que leen los demás. ≤ 60 líneas.
     El estado no se escribe: lo calcula programa.py desde session.md y TASKS.md. -->

## Resumen
Inventario de ingredientes y cuánto gasta cada plato.

## Expone
<!-- Lo que otros módulos pueden usar. - **nombre corto**: qué entrega -->

## Consume
<!-- - id-del-modulo: **nombre corto** — para qué (si es opcional, qué pasa sin él) -->

## Entidades
<!-- Datos de los que este módulo es dueño; nadie más los modifica. - **Término del glosario** -->
