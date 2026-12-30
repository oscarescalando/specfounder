<!-- diseno.template.md — estructura de .specfounder/DISENO.draft.md (y de docs/DISENO.md al emitir).
     Secciones fijas en este orden; el contenido se rellena según el modo elegido.
     Cada valor va con su origen: [confirmado] (el usuario lo aprobó), [extraído archivo:línea]
     (modo B o D), [plantilla] (del kit, sin cambios) o [propuesto] (espera aprobación). -->

# DISENO — Guía de diseño de <nombre del proyecto>

> Guía de referencia de la interfaz. Complementa al SPEC (qué hace el sistema) con cómo se ve y
> cómo se navega. Framework de la plantilla base: Tailwind CSS (configurable). Versión e historial al final.

## 1. Principios

<3-7 reglas cortas que gobiernan toda la interfaz, una por línea, con su número P-n. Ejemplos:
el color comunica; una pantalla = un propósito; solo colores de token; modo oscuro equivalente.>

## 2. Tokens

Tabla `Token · Valor · Uso`. Orden: paleta de marca (primary, accent…), semánticos de estado
(success, warning, danger, info), neutros de superficie (claro y oscuro), tipografía (fuente y
escala), radios y sombras. Todo valor con su etiqueta de origen. Ningún color fuera de esta tabla.

## 3. Layout

Wireframe ASCII del shell común (sidebar/header/main según el proyecto) y reglas de composición:
anchos fijos, comportamiento responsive y del modo oscuro.

```
<wireframe ASCII del shell>
```

## 4. Componentes

Tabla `Componente · Uso · Clase/props clave` — una fila por clase de `componentes.css`
(botonería, badges, cards, formularios, tablas, alertas, modal, y los que añada el proyecto).
Convención: componente nuevo = fila nueva aquí + clase en `.specfounder/plantillas/componentes.css`.

## 5. Mapa de pantallas

Tabla `Pantalla · Ruta prevista · Roles · Estado`, con Estado ∈ Propuesta · Diseñada · Implementada.
Una fila por pantalla. Debajo, un párrafo corto por pantalla que la componga (secciones y
componentes que usa, referenciados por nombre).

## 6. Flujos de navegación

Diagramas Mermaid (`flowchart`) de los recorridos principales entre pantallas. Uno por flujo,
con nombre.

## 7. Fuera de alcance

<lo que explícitamente NO cubre esta guía en esta versión.>

## Historial

| Versión | Fecha | Cambio |
|---|---|---|
| v0.1 | <fecha> | Guía inicial (<modo de origen>: A/B/C/D). |
