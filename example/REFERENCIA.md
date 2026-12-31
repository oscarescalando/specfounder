# Referencia del ejemplo

Qué es cada archivo, qué significa cada código y qué comando produce cada cosa.

## Archivos

### Para leer

| Archivo | Qué es | Quién lo escribe |
|---|---|---|
| `index.html` | Portada del ejemplo | A mano, para este ejemplo |
| `README.md` | Paso a paso | A mano, para este ejemplo |
| `HISTORIA.md`, `historia.html` | Conversación completa | Extraída de las sesiones reales, para este ejemplo |
| `docs/especificacion.html` | Página con mapa, versiones, glosario y avance | `spec_html.py` (no se edita) |
| `docs/spec/PROGRAMA.md` | Lo común a los 24 módulos | `programa.py emitir` |
| `docs/spec/<módulo>/SPEC.md` | Especificación del módulo, en 6 secciones | `programa.py emitir` |
| `docs/spec/<módulo>/CONTRATO.md` | Qué ofrece el módulo, qué necesita y de qué datos es dueño | `programa.py emitir` |
| `docs/DISENO.md` | Guía de diseño de la interfaz: tokens, layout, componentes y mapa de pantallas | `sf-diseno` (skill opcional v2.7.0) |
| `docs/adr/` | Decisiones técnicas difíciles de revertir | `programa.py emitir` |
| `CONTEXT.md` | Glosario: una palabra, un significado | `programa.py emitir` |

Un proyecto tuyo tendrá `docs/` y `CONTEXT.md`, pero no los archivos hechos para este ejemplo.

### Memoria de trabajo: `.specfounder/`

Es una carpeta oculta. De aquí sale todo lo anterior y con esto se retoma una sesión.

| Archivo | Qué guarda |
|---|---|
| `session.md` | Dónde quedó la sesión y cuál es la siguiente acción. Se pone al día en cada guardado |
| `journal.md` | Cada decisión, en orden. Solo se añade |
| `solicitudes/` | El pedido original, sin tocar, y su versión aprobada |
| `PROGRAMA.md`, `CONTEXT.draft.md`, `adr/` | Lo común, en su versión de trabajo |
| `DISENO.draft.md` | La guía de diseño en su versión de trabajo; al aprobarse se copia a `docs/DISENO.md` (skill opcional `sf-diseno`) |
| `plantillas/` | Plantilla base de estilos del proyecto: `tokens.css` (paleta en `@theme`), `componentes.css` y la guía viva `componentes.html` (skill opcional `sf-diseno`) |
| `modulos/<módulo>/MODULO.md` | Contrato del módulo; existe también en los pendientes |
| `modulos/<módulo>/SPEC.draft.md` | Borrador del spec |
| `modulos/<módulo>/session.md`, `journal.md` | Cursor e historial propios del módulo |

## Códigos

| Código | Significa | Dónde se define |
|---|---|---|
| `T-1` … `T-17` | Regla común que cumplen todos los módulos | `docs/spec/PROGRAMA.md` |
| `CP-1` … `CP-4` | Criterio de éxito del producto entero | `docs/spec/PROGRAMA.md` |
| `SC-1`, `SC-2`… | Criterio de éxito de un módulo; cada uno tiene los suyos | `SPEC.md` del módulo |
| `ADR-0001` | Decisión de arquitectura | `docs/adr/` |
| `P1`, `P2`, `P3` | Prioridad: imprescindible, después, más adelante | `MODULO.md` y `SPEC.md` |
| `S1` … `S6` | Sección del spec: visión, usuarios, funciones, flujos, arquitectura, requisitos | `journal.md` |
| `S3.R1`, `S3.LOTE` | Ronda 1 de la sección 3; confirmación de lo ya sabido | `journal.md` |
| `SAAS.R1`… | Ronda del guion para sistemas que usan muchas empresas | `journal.md` |

Palabras del `journal.md`: `SEL` (elección inicial), `SOL` (solicitud), `CANON` (término o regla común), `NOTA`, `EMIT` (documentos emitidos) y `CORTE` (fin de sesión).

## Comandos usados

**Los que escribe la persona**

| Comando | Para qué |
|---|---|
| `/iniciar` | Empezar el proyecto |
| `/retomar` | Seguir donde quedó. Admite texto: `/retomar quiero seguir con usuarios y permisos` |
| `/clear` | Vaciar la conversación tras un corte; es de Claude Code |

**Los que ejecuta SpecFounder por su cuenta**

| Script | Para qué |
|---|---|
| `programa.py iniciar "Facturador"` | Crear el programa |
| `programa.py nuevo <id> "Nombre"` | Dar de alta un módulo |
| `programa.py estado` | Avance, orden y módulo recomendado |
| `programa.py abrir <id>` | Preparar un módulo y decir qué leer |
| `programa.py afecta <id>` | A qué módulos alcanza un cambio |
| `programa.py cambio "…" --modulos a,b` | Marcar módulos cerrados para repasarlos |
| `programa.py revisado <id>` | Quitar la marca tras el repaso |
| `programa.py validar` | Coherencia entre módulos |
| `validar_spec.py <carpeta del módulo>` | Que el spec esté completo |
| `programa.py emitir [<id>]` | Copiar a `docs/` y regenerar la página |

## Los 24 módulos

| Estado | Módulos |
|---|---|
| Especificados | `empresas`, `clientes`, `usuarios`, `notificaciones` |
| Pendientes, P1 | `registro`, `impuestos`, `planes`, `productos`, `proveedores`, `caja`, `compras`, `inventario`, `facturas`, `cobros`, `factura-electronica` |
| Pendientes, P2 | `gastos`, `plataforma`, `precios-cantidad`, `ingredientes`, `importacion`, `cotizaciones`, `mesas`, `reportes` |
| Pendientes, P3 | `horas-proyectos` |

El `registro` es el registro de cambios (quién hizo qué y cuándo), no el alta de una Empresa.
