# DISENO — Guía de diseño de Facturador

> Guía de referencia de la interfaz. Complementa al SPEC (qué hace el sistema) con cómo se ve y cómo se navega.
> Framework de la plantilla base: **Tailwind CSS v4** (tokens en `@theme`, componentes en CSS plano).
> Origen: skill `sf-diseno`, **modo C** (plantilla base del kit) con paleta propuesta y confirmada.
> Cada valor lleva su origen: `[confirmado]` (aprobado por el usuario) · `[plantilla]` (del kit, sin cambios).

## 1. Principios

- **P-1 El dinero se ve primero** `[confirmado]` — importes, saldos y vencimientos destacados: KPI en el panel, columnas `num` alineadas a la derecha en las tablas.
- **P-2 Solo colores de token** `[plantilla]` — ningún hex fuera de `tokens.css`; ningún color genérico de Tailwind (`gray-500`) para la marca.
- **P-3 Una pantalla = un propósito** `[plantilla]` — la excepción es el editor de factura, que va por pasos (stepper) para cumplir CP-2 (3 productos en menos de 1 minuto).
- **P-4 Todo lo que toca dinero deja rastro visible** `[confirmado]` — cada acción muestra quién y cuándo (CP-3); los modales de cobro y anulación lo dicen en pantalla.
- **P-5 El modo oscuro es equivalente** `[plantilla]` — cambia solo la superficie (bloque `.dark` de `componentes.css`), nunca la paleta de marca; nada se comunica solo con color (los badges llevan texto).
- **P-6 Funciona en el teléfono** `[confirmado]` — se usa desde el navegador del móvil (fuera de alcance: app nativa); tablas y KPI colapsan a tarjetas en pantallas estrechas.

## 2. Tokens

Todo en `.specfounder/plantillas/tokens.css`. Resumen de la tabla Token · Valor · Uso:

| Token | Valor | Uso |
|---|---|---|
| `primary-700` | `#0f766e` `[confirmado]` | Color de acción: botones primarios, enlaces, foco |
| `primary-100` / `primary-soft` | `#ccfbf1` | Fondo suave: badges `enviada`, pasos hechos |
| `accent-500` | `#f59e0b` `[confirmado]` | Acento puntual: planes Pro, extras, destacados |
| `success-500` / `danger-500` | `#16a34a` / `#dc2626` `[plantilla]` | Estados de factura: pagada / vencida |
| `warning-500` | `#d97706` `[plantilla]` | Pendiente y avisos de límite del plan |
| `info-500` | `#2563eb` `[plantilla]` | Avisos informativos (DIAN, numeración) |
| `neutral-50…900` (slate) | escala `[plantilla]` | Superficies y texto, claro y oscuro |
| `--font-sans` | `"Inter", system-ui` `[plantilla]` | De partida; se cambia cuando haya marca |
| `--radius-card` / `--radius-control` | `12px` / `8px` `[plantilla]` | Cards y controles |
| `--shadow-card` / `--shadow-pop` | sombras suaves `[plantilla]` | Cards y modales/desplegables |

Superficies: claro (`--ds-*` en `:root`) bg `#f8fafc`, superficie `#ffffff`, borde `#e2e8f0`, texto `#0f172a`; oscuro (`.dark`) bg `#0f172a`, superficie `#1e293b`, borde `#334155`, texto `#e2e8f0`.

## 3. Layout

Shell autenticado: sidebar de navegación por módulos (colapsa a barra inferior en móvil), header con Empresa activa, plan y KPI de facturas restantes, y `main` con el contenido.

```
┌────────────┬──────────────────────────────────────────────┐
│ SIDEBAR    │ HEADER  Empresa: Café Don Óscar · Básico 128/300 │
│ (260px)    ├──────────────────────────────────────────────┤
│ Panel      │                                              │
│ Facturas   │  MAIN                                        │
│ Clientes   │  (una pantalla = un propósito, P-3)          │
│ Productos  │                                              │
│ Cobros     │                                              │
│ Reportes   │                                              │
│ Usuarios   │                                              │
│ ⚙ Config   │                                              │
└────────────┴──────────────────────────────────────────────┘
Sin shell: /login, /registro y el Portal del Cliente (móvil primero).
```

## 4. Componentes

Tabla `Componente · Uso · Clase/props clave` — todo en `.specfounder/plantillas/componentes.css`; guía viva en `.specfounder/plantillas/componentes.html`.

| Componente | Uso | Clase/props clave |
|---|---|---|
| Botones (6 variantes, 3 tamaños) | Acciones; primario = una por pantalla `[plantilla]` | `.btn .btn-primary/.secondary/.ghost/.danger/.sm/.lg` |
| Badges de estado | Estados de factura y de proceso `[plantilla]` | `.badge .badge-success/warning/danger/neutral/primary` |
| Card | Contenedor de fichas y secciones `[plantilla]` | `.card .card-header/-body/-footer` |
| **KPI** (propio) | Panel y reportes: total por cobrar, vencidas, tope del plan `[confirmado]` | `.kpi .kpi-label/-value/-delta` |
| Formularios | Todos los formularios `[plantilla]` | `.form-label/-control/-help/-error` |
| Tablas | Listas (facturas, clientes, productos) `[plantilla]` | `.table` + `.num` para importes (P-1) |
| **Stepper** (propio) | Editor de factura por pasos (P-3) `[confirmado]` | `.stepper .step .step-num .step-activo/-hecho` |
| Alertas | Avisos de plan, DIAN y errores `[plantilla]` | `.alert .alert-info/-success/-warning/-danger` |
| Modal | Cobros, anulaciones y confirmaciones con rastro (P-4) `[plantilla]` | `.modal-backdrop .modal .modal-header/-body/-footer` |

Convención: componente nuevo = fila nueva aquí + clase nueva en `componentes.css` (así nacieron KPI y Stepper).

## 5. Mapa de pantallas

Todas `Propuesta` (el proyecto no tiene código todavía). Rutas previstas; Roles según los perfiles del SPEC (Dueño, Administrador, Vendedor, Mesero, Contador, Cliente).

| Pantalla | Ruta prevista | Roles | Estado |
|---|---|---|---|
| Login | `/login` | público | Propuesta |
| Registro de Empresa (elige versión) | `/registro` | público | Propuesta |
| Panel (KPI + accesos) | `/panel` | todos los internos | Propuesta |
| Facturas (lista) | `/facturas` | Dueño, Administrador, Vendedor, Contador | Propuesta |
| Factura nueva (editor por pasos) | `/facturas/nueva` | Dueño, Administrador, Vendedor | Propuesta |
| Factura (detalle, PDF, envío) | `/facturas/:id` | ídem + Contador reenvía | Propuesta |
| Clientes (lista y ficha unificada) | `/clientes`, `/clientes/:id` | ídem | Propuesta |
| Productos y servicios | `/productos` | Dueño, Administrador | Propuesta |
| Cobros | `/cobros` | Dueño, Administrador, Contador | Propuesta |
| Gastos y compras | `/gastos`, `/compras` | Dueño, Administrador | Propuesta |
| Reportes | `/reportes` | Dueño, Administrador, Contador | Propuesta |
| Usuarios y permisos | `/usuarios` | Dueño, Administrador | Propuesta |
| Notificaciones | `/notificaciones` | Dueño, Administrador, Contador | Propuesta |
| Configuración (versión, plan, extras) | `/configuracion` | Dueño | Propuesta |
| **Portal del Cliente** (ver y pagar) | `/c/:empresa/facturas/:id` | Cliente | Propuesta |

El Panel compone 4 KPI (Total por cobrar, Facturas del mes, Vencidas, Tope del plan) y accesos a las pantallas del módulo activo. La ficha de Cliente reúne datos de Clientes y de Notificaciones (unión de fichas). El Portal del Cliente va sin shell, pensado para el teléfono: total, estado, botón de pago e historial de esa factura.

## 6. Flujos de navegación

```mermaid
flowchart LR
  R[Registro de Empresa] --> P[Panel]
  P --> FN[Factura nueva: 4 pasos] --> FD[Factura: detalle]
  FD -->|registrar| C[Cobro] --> FD
  FD -->|correo / WhatsApp| CL[Portal del Cliente]
  CL -->|pagar| PAG[Pasarela] --> CL
```

```mermaid
flowchart LR
  L[Login] --> P[Panel] --> REP[Reportes] --> FD[Factura: detalle]
```

## 7. Fuera de alcance

- Logo y marca definitivos (la tipografía Inter y la paleta teal son de partida).
- Temas de color por edición (Comercio, Servicios, Restaurantes, Distribuidores): una sola paleta para todas.
- Diseño de correos y mensajes de WhatsApp (lo define el módulo Notificaciones, no esta guía).
- Aplicación móvil nativa.

## Historial

| Versión | Fecha | Cambio |
|---|---|---|
| v0.1 | 2026-12-30 | Guía inicial. Modo C (plantilla base del kit) con paleta teal/ámbar propuesta y confirmada; componentes propios: KPI y Stepper. |
