# Plantilla base Tailwind CSS — qué es, por qué así y cómo adaptarla

## Qué es

Los tres archivos de esta carpeta forman la plantilla base de estilos que viaja con el kit:

| Archivo | Qué contiene | Dónde acaba en el proyecto |
|---|---|---|
| `tokens-tailwind.css` | El bloque `@theme` (paleta, tipografía, radios, sombras) con una paleta NEUTRA de ejemplo | `.specfounder/plantillas/tokens.css` (con la paleta real del proyecto) |
| `componentes-tailwind.css` | Clases de componentes en CSS plano con variables `--ds-*` (botones, cards, formularios, tablas, badges, alertas, modal) | `.specfounder/plantillas/componentes.css` |
| `componentes.html` | Guía viva de componentes: swatches, piezas y su código, sin build | opcional, junto a las plantillas |

Integración final en la app (Tailwind v4 con Vite o similar):

```css
@import 'tailwindcss';
@custom-variant dark (&:where(.dark, .dark *));   /* dark mode por clase en <html> */
@theme static { /* pegar el contenido de tokens.css */ }
@import './componentes.css';
```

## Por qué así

- **Tailwind v4 configura en CSS, no en `tailwind.config.js`**: el bloque `@theme` genera utilidades (`bg-primary-600`, `text-neutral-500`) y sirve igual para el prototipo (CDN `@tailwindcss/browser@4`, sin build) que para el build final. Un solo archivo de tokens en los dos mundos.
- **Dos capas, no una:** las utilidades Tailwind para lo puntual y las clases de componentes de `componentes.css` para lo repetido (`.btn-primary`, `.card`). El mismo CSS funciona en el prototipo estático y en el framework final (Blade, JSX, Razor…), porque no usa `@apply` ni dependencias del build.
- **Los colores son el requisito de entrada:** la paleta de `tokens.css` es lo primero que existe; todo lo demás la referencia. Por eso sf-diseno la exige antes de cualquier modo.

## Reglas de uso (bien / mal)

- **Bien:** color solo por token — `bg-primary-600`, `var(--ds-surface)`, `border-border`.
- **Mal:** hex sueltos en las vistas (`#440099`) o colores genéricos de Tailwind para la marca (`bg-gray-500`, `text-blue-600`). Si aparece en el modo D, márcalo como inconsistente y propón el token.
- **Bien:** un componente repetido (botón, card, fila de tabla) vive como clase en `componentes.css` y se documenta en la guía.
- **Mal:** redefinir el mismo botón con utilidades distintas en cada pantalla. Si se detecta, es candidata a clase nueva.

## Adaptar a otro framework (la guía no cambia)

La guía de diseño (`DISENO.draft.md`) es neutra: principios, tokens, layout, componentes y pantallas valen para cualquier stack. Solo la plantilla cambia:

- **Tailwind v3:** los mismos tokens van a `tailwind.config.js` (`theme.extend.colors`, `borderRadius`, `boxShadow`, `fontFamily`); `componentes.css` queda igual (solo usa variables CSS y atributos estándar).
- **CSS plano (sin framework):** convierte el `@theme` a variables `:root` (`--color-primary-600: …`) y usa las clases de componentes tal cual; las utilidades de Tailwind se sustituyen por las clases de componentes o CSS propio.
- **Otro sistema (Bootstrap, MUI…):** mapea cada token a su mecanismo de theming (custom properties, `createTheme`) y documenta el mapeo en la guía, sección Tokens, columna Uso.

## Layouts: uno por tipo de uso, todos con los mismos tokens

La interfaz NO es un solo shell. El inventario mínimo que la guía debe fijar: **Público** (informativa, con su propio menú y footer), **Auth** (login/registro/recuperación, sin menú, con su flujo propio), **App** (el administrativo, menú filtrado por perfil), **Portal externo** (lo que un B2B muestra a los clientes de su cliente), **Exportación** (PDF/Excel, SIN navegación) y, en B2B, **Admin del sistema** (otra ruta, su propio login y shell). Reglas:

- **Mismos tokens en todos:** ningún layout lleva paleta propia; lo que cambia por layout es la estructura y sus componentes. Así el Admin total y el Portal comparten la marca sin copiar CSS.
- **Exportación:** clases auxiliares en `componentes.css` (`.no-print`, `.print-only`) y los documentos con su propio contenedor limpio; para PDF se estila con `@media print` (sin sidebar ni header, página carta, sin sombras) en vez de duplicar estilos.
- **Auth:** el layout más simple (centrado, sin menú) pero con sus componentes propios: `.code-input` para el OTP y el formulario de política de contraseñas.
- **Bien:** un header por layout, definido en la guía. **Mal:** un solo header con menú que se "esconde" por CSS según la página.

## Modo oscuro

La plantilla trae el patrón por clase: `@custom-variant dark` en la app y un bloque `.dark` que sobrescribe las variables de superficie (`--ds-bg`, `--ds-surface`, `--ds-border`, `--ds-text…`) en `componentes.css`. La paleta de marca (`primary`, `accent`, éxito/alarma) NO cambia entre claro y oscuro: si el proyecto necesita otra cosa, es una decisión que se anota en la guía, apartado Principios.
