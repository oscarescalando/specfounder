# DISENO — Guía de diseño de Facturador

> Guía de referencia de la interfaz. Complementa al SPEC (qué hace el sistema) con cómo se ve y cómo se navega.
> Framework de la plantilla base: **Tailwind CSS v4** (tokens en `@theme`, componentes en CSS plano).
> Origen: skill `sf-diseno`, **modo C** (plantilla base del kit) con paleta propuesta y confirmada.
> Cada valor lleva su origen: `[confirmado]` (aprobado por el usuario) · `[plantilla]` (del kit, sin cambios) · `[propuesto]` (espera aprobación).

## 1. Principios

- **P-1 El dinero se ve primero** `[confirmado]` — importes, saldos y vencimientos destacados: KPI en el panel, columnas `num` alineadas a la derecha en las tablas.
- **P-2 Solo colores de token** `[plantilla]` — ningún hex fuera de `tokens.css`; ningún color genérico de Tailwind (`gray-500`) para la marca. Los tokens son comunes a TODOS los layouts.
- **P-3 Una pantalla = un propósito** `[plantilla]` — la excepción es el editor de factura, que va por pasos (stepper) para cumplir CP-2 (3 productos en menos de 1 minuto).
- **P-4 Todo lo que toca dinero deja rastro visible** `[confirmado]` — cada acción muestra quién y cuándo (CP-3); los modales de cobro y anulación lo dicen en pantalla.
- **P-5 El modo oscuro es equivalente** `[plantilla]` — cambia solo la superficie (bloque `.dark` de `componentes.css`), nunca la paleta de marca; nada se comunica solo con color (los badges llevan texto).
- **P-6 Funciona en el teléfono** `[confirmado]` — se usa desde el navegador del móvil (fuera de alcance: app nativa); tablas y KPI colapsan a tarjetas en pantallas estrechas; el Portal del Cliente es móvil primero.
- **P-7 Lo que un perfil no puede ver no se renderiza** `[propuesto]` — ni se oculta con CSS: si la ruta de fondo no corresponde, responde ella.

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

## 3. Layouts

La interfaz NO es un solo shell: cada tipo de uso lleva su layout, con su menú, header, footer y componentes propios. Todos comparten los mismos tokens (P-2).

| Layout | Acceso | Menú/Header/Footer | Uso |
|---|---|---|---|
| **Público** | todos, sin sesión `[confirmado]` | propio: menú «Qué es · Versiones · Planes · Contacto», header con CTA «Entrar / Registrar mi Empresa», footer completo | landing informativa y páginas de planes y contacto; lleva a registro o login |
| **Auth** | invitado `[plantilla]` | header y footer mínimos, **sin menú de navegación** | login, registro de Empresa, recuperación; flujo y estilos propios (centrado, tarjeta única) |
| **App** (administrativo) | con sesión, según perfil `[confirmado]` | sidebar filtrado por perfil + header con Empresa activa, plan y tope de facturas | el sistema de la Empresa: carga objetos y contenidos; secciones ocultas por seguridad (P-7) |
| **Portal del Cliente** | Cliente externo `[confirmado]` | propio, sin menú del App, móvil primero | ver y pagar las facturas que la Empresa le envió |
| **Exportación** | con sesión `[propuesto]` | **NINGUNO**: sin sidebar ni header (`no-print`) | factura PDF y reportes Excel/CSV: documento limpio de impresión, página carta, sin sombras |
| **Admin de Facturador** | solo equipo de Facturador, ruta `/admin` `[confirmado]` | su **propio login** (layout Auth reutilizado con marca de administración) y su propio shell | administración total: todas las Empresas, planes, uso y soporte; mismos tokens, otro menú |

**App:** sidebar de grupos (ver §4) que colapsa a barra inferior en móvil; header fijo con selector de Empresa (el usuario puede pertenecer a varias), badge del plan y contador de facturas restantes.

**Admin de Facturador:** mismo esqueleto que el App (sidebar + header) pero con menú propio (Empresas, Planes y uso, Soporte, Configuración del sistema) y un indicio visual permanente de que es administración (banda superior con el color de acento) para no confundirlo con el sistema de una Empresa.

**Dashboards por perfil** `[propuesto]` — el Panel tiene variante por perfil, no solo el menú:
- **Dueño / Administrador:** KPI global (total por cobrar, facturas del mes, vencidas, tope del plan) + accesos.
- **Vendedor:** sus facturas y cobros del mes, meta si la hay; sin datos de otras áreas.
- **Mesero (Restaurantes):** cobros del día y mesas abiertas; sin reportes.
- **Contador:** vencidas, impuestos del período y facturas por cobrar; lectura.

## 4. Menús y navegación por perfil

Estructura base del menú del App por perfil — decidida aquí, no en plena implementación. Lo que un perfil no puede ver **no se renderiza** (P-7).

| Perfil | Grupos y enlaces visibles |
|---|---|
| **Dueño** `[confirmado]` | Todos: Panel · Facturas · Clientes · Productos · Cobros · Compras · Gastos · Reportes · Usuarios · Notificaciones · Configuración (versión, plan, extras) |
| **Administrador** `[propuesto]` | Igual que el Dueño excepto Configuración; el Dueño puede devolvérsela |
| **Vendedor** `[propuesto]` | Panel (el suyo) · Facturas · Clientes · Productos (consulta) |
| **Mesero** `[propuesto]` | Panel de caja/mesas · Facturas (crear desde mesa) · Clientes (consulta) |
| **Contador** `[propuesto]` | Facturas (lectura) · Cobros · Gastos · Compras · Reportes; sin Usuarios ni Configuración |
| **Cliente** | Solo el Portal (este perfil no entra al App) |

**Público:** «Qué es · Versiones · Planes · Contacto» + CTA. **Portal del Cliente:** sin menú; la factura y su historial. **Admin:** Empresas · Planes y uso · Soporte · Configuración del sistema.

## 5. Componentes

Tabla `Componente · Uso · Clase/props clave` — todo en `.specfounder/plantillas/componentes.css`; guía viva en `.specfounder/plantillas/componentes.html`.

| Componente | Uso | Clase/props clave |
|---|---|---|
| Botones (6 variantes, 3 tamaños) | Acciones; primario = una por pantalla `[plantilla]` | `.btn .btn-primary/.secondary/.ghost/.danger/.sm/.lg` |
| Badges de estado | Estados de factura y de proceso `[plantilla]` | `.badge .badge-success/warning/danger/neutral/primary` |
| Card | Contenedor de fichas y secciones `[plantilla]` | `.card .card-header/-body/-footer` |
| **KPI** (propio) | Panel y reportes: total por cobrar, vencidas, tope del plan `[confirmado]` | `.kpi .kpi-label/-value/-delta` |
| Formularios | Todos los formularios `[plantilla]` | `.form-label/-control/-help/-error` |
| Tablas | Listas (facturas, clientes, productos) `[plantilla]` | `.table` + `.num` para importes (P-1) |
| **Stepper** (propio, App) | Editor de factura por pasos (P-3) `[confirmado]` | `.stepper .step .step-num .step-activo/-hecho` |
| **Código OTP** (Auth) | Paso OTP del login por pasos y confirmación sensible `[plantilla]` | `.code-input` |
| Exportación | Ayudas de impresión: ocultar navegación, mostrar solo el documento `[plantilla]` | `.no-print` / `.print-only` + `@media print` |
| Alertas | Avisos de plan, DIAN y errores `[plantilla]` | `.alert .alert-info/-success/-warning/-danger` |
| Modal | Cobros, anulaciones y confirmaciones con rastro (P-4) `[plantilla]` | `.modal-backdrop .modal .modal-header/-body/-footer` |

Convención: componente nuevo = fila nueva aquí + clase nueva en `componentes.css` (así nacieron KPI y Stepper).

## 6. Mapa de pantallas

Todas `Propuesta` (el proyecto no tiene código todavía). Rutas previstas; Roles según los perfiles del SPEC.

| Pantalla | Ruta prevista | Layout | Roles | Estado |
|---|---|---|---|---|
| Landing «Qué es Facturador» | `/` | Público | público | Propuesta |
| Versiones y Planes / Contacto | `/planes`, `/contacto` | Público | público | Propuesta |
| Login (por pasos + OTP) | `/login` | Auth | invitado | Propuesta |
| Registro de Empresa (elige versión) | `/registro` | Auth | invitado | Propuesta |
| Recuperación de contraseña | `/recuperar`, `/restablecer` | Auth | invitado | Propuesta |
| Panel (variante por perfil, §3) | `/panel` | App | todos los internos | Propuesta |
| Facturas (lista) | `/facturas` | App | Dueño, Administrador, Vendedor, Contador | Propuesta |
| Factura nueva (editor por pasos) | `/facturas/nueva` | App | Dueño, Administrador, Vendedor | Propuesta |
| Factura (detalle, PDF, envío) | `/facturas/:id` | App | ídem + Contador reenvía | Propuesta |
| Factura imprimible (PDF) | `/facturas/:id/pdf` | Exportación | ídem | Propuesta |
| Clientes (lista y ficha unificada) | `/clientes`, `/clientes/:id` | App | ídem | Propuesta |
| Productos y servicios | `/productos` | App | Dueño, Administrador, Vendedor (consulta) | Propuesta |
| Cobros | `/cobros` | App | Dueño, Administrador, Contador | Propuesta |
| Gastos y compras | `/gastos`, `/compras` | App | Dueño, Administrador, Contador (lectura) | Propuesta |
| Reportes (y su exportación) | `/reportes` | App + Exportación | Dueño, Administrador, Contador | Propuesta |
| Usuarios y permisos | `/usuarios` | App | Dueño, Administrador | Propuesta |
| Notificaciones | `/notificaciones` | App | Dueño, Administrador, Contador | Propuesta |
| Configuración (versión, plan, extras) | `/configuracion` | App | Dueño | Propuesta |
| Portal: ver y pagar factura | `/c/:empresa/facturas/:id` | Portal del Cliente | Cliente | Propuesta |
| Admin: login | `/admin/login` | Auth (marca de admin) | equipo de Facturador | Propuesta |
| Admin: Empresas, plan y uso | `/admin/empresas`, `/admin/planes` | Admin de Facturador | equipo de Facturador | Propuesta |

La ficha de Cliente reúne datos de Clientes y de Notificaciones (unión de fichas). El Portal del Cliente va sin shell, pensado para el teléfono: total, estado, botón de pago e historial de esa factura.

## 7. Flujos de navegación

```mermaid
flowchart LR
  L2[Landing pública] -->|Entrar| LG[Login por pasos + OTP]
  L2 -->|Registrar| RG[Registro de Empresa] --> LG
  LG --> P[Panel App] --> FN[Factura nueva: 4 pasos] --> FD[Factura: detalle]
  FD -->|registrar| C[Cobro] --> FD
  FD -->|correo / WhatsApp| CL[Portal del Cliente]
  CL -->|pagar| PAG[Pasarela] --> CL
  FD -->|PDF| X[Exportación]
```

```mermaid
flowchart LR
  AL[Login admin] --> AE[Admin: Empresas] --> AP[Admin: Planes y uso]
```

## 8. Acceso seguro

Cómo se entra y se protege la sesión, decidido aquí (patrón: login por pasos):

- **Modo de acceso** `[propuesto]` — por pasos: correo → contraseña → **código OTP de 6 dígitos** que llega por correo, o por WhatsApp si el plan lo incluye (Gratis: solo correo). El código vence a los **5 minutos**, admite **5 intentos** y **3 reenvíos**; cada reenvío invalida el anterior.
- **Bloqueos** `[propuesto]` — 4 fallos de contraseña ⇒ bloqueo creciente 5 / 15 / 30 minutos; bloqueo definitivo con motivo, solo desde el Admin de Facturador.
- **Vigencia de claves** `[propuesto]` — la contraseña vence cada **90 días** (configurable por el Dueño); la pantalla de cambio forzado muestra la lista de requisitos de la política (largo, mayúscula, número, sin datos de la Empresa).
- **Recuperación** `[plantilla]` — olvidé mi contraseña → enlace → nueva contraseña → confirmación, sobre el layout Auth; el enlace nuevo invalida el anterior y cierra las sesiones activas del usuario.
- **Confirmación para acciones sensibles** `[propuesto]` — registrar cobro, anular factura y cambiar permisos piden reconfirmar (contraseña o OTP) antes de ejecutarse (P-4).
- **Sesiones** `[propuesto]` — el Dueño ve las sesiones activas de los usuarios de su Empresa y las cierra; el Admin de Facturador hace lo mismo con cualquier cuenta.
- **Admin de Facturador** `[propuesto]` — mismo patrón, más estricto: OTP siempre obligatorio, sin excepciones por plan.

## 9. Fuera de alcance

- Logo y marca definitivos (la tipografía Inter y la paleta teal son de partida).
- Temas de color por edición (Comercio, Servicios, Restaurantes, Distribuidores): una sola paleta para todas.
- Diseño de correos y mensajes de WhatsApp (lo define el módulo Notificaciones, no esta guía).
- Aplicación móvil nativa.
- Aplicaciones autenticadoras de 2FA (TOTP): después del OTP por correo/WhatsApp.

## Historial

| Versión | Fecha | Cambio |
|---|---|---|
| v0.1 | 2026-12-30 | Guía inicial. Modo C (plantilla base del kit) con paleta teal/ámbar propuesta y confirmada; componentes propios: KPI y Stepper. |
| v0.2 | 2026-12-30 | Layouts (6, con exportación y admin total), menús y dashboards por perfil, componente de OTP y acceso seguro (login por pasos, vigencia, recuperación). |
