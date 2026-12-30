---
programa: "{{nombre}}"
---

# Programa — {{nombre}}

<!-- Lo que vale para TODOS los módulos. Un módulo lo hereda y no lo vuelve a preguntar.
     Se carga en cada sesión de módulo: mantenlo ≤ 150 líneas. El detalle va en el SPEC de cada módulo. -->

## Visión
<≤ 2 párrafos: por qué existe, qué problema resuelve, qué lo hace distinto>

## Criterios de éxito
<!-- CP-n = criterio del programa. Los SC-n son de cada módulo. -->
- **CP-1:** <medible, de todo el producto>

## Fuera de alcance
- <qué no hace la primera versión>

## Supuestos sin validar
- <lo que se da por cierto y quién lo confirma>

## Ediciones
<!-- La primera columna es el nombre que usan los módulos en `ediciones`. -->
| Edición | Para quién | Qué la distingue |
|---|---|---|

## Planes
| Plan | Edición | Límites | Al superar el límite |
|---|---|---|---|

## Perfiles de usuario
<!-- El primero es el usuario principal. -->
| Perfil | Alcance | Puede |
|---|---|---|

## Políticas transversales
<!-- Una línea por política, con id T-n. Un módulo solo escribe sus excepciones. -->
- **T-1 · <tema>:** <regla que cumple todo módulo>

## Arquitectura
<!-- Solo lo que comparten todos los módulos; las decisiones difíciles de revertir, además, en adr/. -->
- **Dónde se usa:** <web, móvil, escritorio…>
- **Tecnologías ya decididas:** <o «a decidir en el plan»>
- **Servicios externos:** <pagos, correo, autoridad fiscal…>

## Módulos
<!-- modulos:inicio — generado por programa.py indice; no lo edites a mano -->
<!-- modulos:fin -->
