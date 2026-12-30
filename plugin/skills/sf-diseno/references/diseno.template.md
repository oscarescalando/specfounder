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
Los tokens son COMUNES a todos los layouts: ninguno lleva paleta propia.

## 3. Layouts

La interfaz NO es un solo shell: cada tipo de uso lleva su layout, con su menú, su header, su
footer y sus componentes propios. Primero el inventario, luego un apartado por layout.

Tabla `Layout · Acceso · Menú · Uso` — el inventario mínimo que hay que decidir SIEMPRE:

| Layout | Acceso | Menú/Header/Footer | Uso |
|---|---|---|---|
| **Público** | todos, sin sesión | sí, propio | páginas informativas: qué es el sistema, planes, contacto; con CTA a registro/login |
| **Auth** | invitado | header/footer propios, SIN menú | login, registro, recuperación; con su propio flujo y estilos |
| **App** (administrativo) | con sesión, según perfil | sí, filtrado por perfil | el sistema: carga objetos y contenidos; secciones ocultas por seguridad |
| **Portal externo** (si es B2B) | usuario externo | propio, sin menú del app | lo que el cliente muestra a SUS clientes (tienda, pagos, consultas) |
| **Exportación** | con sesión | NINGUNO (sin navegación) | documentos a PDF/Excel: factura, reportes; diseño limpio de impresión |
| **Admin del sistema** (si es B2B) | equipo del proveedor, otra ruta | propio | administración total: su propio login y shell, MISMOS tokens |

Después, UN apartado por layout: composición (header, menú, footer, main), comportamiento
responsive y, si aplica, cómo filtra sus secciones por perfil. Incluir aquí los **dashboards por
perfil**: cada perfil puede tener su propio panel (KPI y accesos), no solo una variante del menú.

## 4. Menús y navegación por perfil

La estructura BASE de cada menú, por layout y perfil — decidirla aquí, no durante la
implementación (es el contexto que más se pierde si se deja para después).

Tabla `Layout · Perfil · Grupos y enlaces visibles`. Para el App, una fila por perfil con sus
grupos de menú; el resto de layouts con sus enlaces fijos (Público, Portal). Si un perfil no ve
un grupo, no se renderiza (no se oculta): la ruta de fondo le da su propia respuesta.

## 5. Componentes

Tabla `Componente · Uso · Clase/props clave` — una fila por clase de `componentes.css`
(botonería, badges, cards, formularios, tablas, alertas, modal, y los que añada el proyecto).
Convención: componente nuevo = fila nueva aquí + clase en `.specfounder/plantillas/componentes.css`.
Los componentes propios de un layout (p. ej. el stepper del editor) se marcan con el layout que
los usa. En Acceso seguro: el campo de código OTP (`.code-input`).

## 6. Mapa de pantallas

Tabla `Pantalla · Ruta prevista · Layout · Roles · Estado`, con Estado ∈ Propuesta · Diseñada ·
Implementada. Una fila por pantalla, INDICANDO su layout (la misma pieza puede existir en dos
layouts: el dashboard del App y el del Admin no son la misma pantalla). Debajo, un párrafo corto
por pantalla que la componga.

## 7. Flujos de navegación

Diagramas Mermaid (`flowchart`) de los recorridos principales ENTRE layouts y dentro de cada uno:
público → auth → app; portal; exportación. Uno por flujo, con nombre.

## 8. Acceso seguro

Cómo se entra y se protege la sesión (patrón de referencia: login por pasos). Decidir aquí, no en
plena implementación:

- **Modo de acceso:** contraseña sola, o por pasos con segundo factor (correo → contraseña → código OTP de N dígitos, con vigencia TTL, límite de intentos y reenvío acotado).
- **Bloqueos:** qué pasa tras N fallos de contraseña (bloqueo creciente 5/15/30 min, bloqueo definitivo con motivo).
- **Vigencia de claves:** si la contraseña vence (cada N días configurable) y la pantalla de cambio forzado con la lista de requisitos de la política.
- **Recuperación:** forgot → reset → confirm, sobre el layout Auth; qué invalida (enlaces anteriores, sesiones activas).
- **Confirmación para acciones sensibles:** re-confirmar contraseña (o OTP) antes de cobros, anulaciones y cambios de permisos.
- **Sesiones:** lista de sesiones activas por usuario y cierre en caliente desde la administración.

## 9. Fuera de alcance

<lo que explícitamente NO cubre esta guía en esta versión.>

## Historial

| Versión | Fecha | Cambio |
|---|---|---|
| v0.1 | <fecha> | Guía inicial (<modo de origen>: A/B/C/D). |
