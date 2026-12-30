# Ejemplo: Facturador, de una idea a su documentación

Así queda un proyecto creado con SpecFounder v2.6.0. **Facturador** es un sistema de facturación que se vende a pequeñas empresas, con 4 versiones, 3 planes, varios perfiles y 24 módulos relacionados. Todo empezó con este mensaje:

> Quiero hacer un sistema de facturación para venderlo a pequeñas empresas y que cada una lleve ahí su gestión. Muchos usuarios con distintos perfiles, que todo quede registrado, que cuando una empresa se registre se le cree su propia página, con planes, y pienso tener 4 versiones según el tipo de negocio. Van a ser más de 12 módulos.

## Por dónde empezar

| Quiero… | Abre |
|---|---|
| Ver el resultado | [`index.html`](index.html), con doble clic: es la portada y lleva a todo lo demás |
| Ver el mapa de módulos y lo decidido | [`docs/especificacion.html`](docs/especificacion.html) |
| Ver la guía de diseño de la interfaz | [`docs/DISENO.md`](docs/DISENO.md), con la guía viva de componentes en [`.specfounder/plantillas/componentes.html`](.specfounder/plantillas/componentes.html) |
| Leer la conversación completa | [`HISTORIA.md`](HISTORIA.md), o [`historia.html`](historia.html) en el navegador |
| Saber qué es cada archivo y cada código | [`REFERENCIA.md`](REFERENCIA.md) |

GitHub muestra los `.html` como código. Para verlos como página, descarga el repositorio y ábrelos en tu equipo; no necesitan internet.

## Qué hay hecho y qué no

- **Hecho:** lo común a todo el sistema y 4 módulos especificados: Empresas, Clientes, Usuarios y permisos, y Notificaciones.
- **Hecho además:** la guía de diseño de la interfaz ([`docs/DISENO.md`](docs/DISENO.md)), con la skill opcional `sf-diseno` (v2.7.0): tokens, 6 layouts (público, auth, app, portal, exportación y admin), menús y dashboards por perfil, acceso seguro (login por pasos con OTP) y mapa de pantallas, sin código.
- **Pendiente:** los otros 20 módulos tienen nombre, resumen, prioridad y dependencias, pero no su entrevista. El siguiente es Registro de cambios.
- **No hay código ni tareas.** El ejemplo llega hasta la especificación.

## Paso a paso: cómo se creó

### 1. Instalar SpecFounder en una carpeta vacía

Desde la raíz de este repositorio:

```bash
./scripts/install-claude-code.sh /ruta/a/tu-proyecto
```

El kit instalado (`.claude/`) y su `CLAUDE.md` no se incluyen aquí para no duplicarlos.

### 2. Definir lo común (sesiones 1 y 2, 18 respuestas)

1. Se escribe `/iniciar` y se contesta de una en una: qué es (código), metodología (SDD genérico), si es nuevo y si el avance va en git.
2. Se cuenta la idea. SpecFounder la guarda [tal como se escribió](.specfounder/solicitudes/2026-12-30-facturador.md) y pide aprobar su resumen.
3. Al ver tantos módulos, **propone trabajar por módulos** (modo programa).
4. Se elige la Visión entre tres alternativas.
5. Se corta la sesión, y la siguiente sigue con `/retomar`: perfiles, planes, límites, impagos, seguridad y arquitectura.
6. Se aprueba la lista de 24 módulos con sus dependencias.

**Queda:** [`PROGRAMA.md`](docs/spec/PROGRAMA.md), el glosario [`CONTEXT.md`](CONTEXT.md) y la decisión [ADR-0001](docs/adr/0001-datos-en-una-sola-base.md).

### 3. Especificar los módulos, uno a uno (sesiones 3 a 11, 48 respuestas)

| Módulo | Sesiones | Respuestas | Qué enseña del proceso |
|---|---|---|---|
| [Empresas](docs/spec/empresas/SPEC.md) | 3 y 4 | 13 | Cerrar a mitad de módulo y retomar sin repetir preguntas |
| [Clientes](docs/spec/clientes/SPEC.md) | 5 | 10 | Una revisión independiente encuentra 4 problemas graves antes de aprobar |
| [Usuarios y permisos](docs/spec/usuarios/SPEC.md) | 6 | 11 | Un cambio común obliga a repasar los módulos ya cerrados |
| [Notificaciones](docs/spec/notificaciones/SPEC.md) | 7 a 11 | 14 | Cortes por tamaño del contexto y rechazo de un dato falso |

Cada módulo sigue los mismos pasos:

1. **`/retomar`** en una sesión nueva. SpecFounder dice qué módulo toca, o se pide otro.
2. **Entrevista** en rondas de hasta 4 preguntas, cada una con su recomendación. Se puede contestar «sí a todo», cambiar una o corregir algo anterior.
3. **Comprobación** con scripts: `validar_spec.py` y `programa.py validar`.
4. **Revisión independiente** de contradicciones. Desde Clientes la hizo un sub-agente.
5. **Aprobación** del cliente.
6. **Emisión:** los documentos pasan a `docs/` y se actualiza la página HTML.
7. **`/clear`** y vuelta al paso 1 con el módulo siguiente.

### 4. Cuando un módulo cambia algo común

En Notificaciones, el cliente pidió que el Contador pudiera reenviar facturas. Eso cambiaba una regla de todo el sistema, así que SpecFounder pidió permiso, corrigió la regla, marcó los tres módulos cerrados y los repasó. Está en la [sesión 9](HISTORIA.md#sesion-9).

### 5. La guía de diseño (opcional, `sf-diseno`)

Después de lo común, la skill opcional `sf-diseno` fijó cómo se ve la interfaz:

1. Pidió primero una **paleta base de colores** (el prerrequisito de todo) y, al pedírsele propuesta, ofreció tres; quedó la teal de acción con acento ámbar.
2. Trabajó en **modo C** (plantilla base del kit) y la adaptó: componentes propios `KPI` (panel y reportes) y `Stepper` (editor de factura por pasos).
3. Preguntó **qué layouts necesita el sistema** y qué ve cada perfil en cada menú — público (landing con planes y contacto), auth (sin menú), app (sidebar por perfil), portal del Cliente, exportación a PDF y el admin total de Facturador en su propia ruta.
4. Fijó el **acceso seguro** antes de implementar: login por pasos con OTP de 6 dígitos, bloqueos por fallos, vigencia de la contraseña y recuperación.
5. Dejó la plantilla en `.specfounder/plantillas/` (`tokens.css` con el bloque `@theme`, `componentes.css` y la guía viva `componentes.html`, que se abre con doble clic) y la guía aprobada en [`docs/DISENO.md`](docs/DISENO.md). En el plan, estas tareas base van en la **primera fase** de implementación.

## Pruébalo tú

Copia esta carpeta fuera del repositorio, instala el kit en la copia y sigue desde donde quedó:

```bash
cp -R example ~/facturador-prueba
```

```bash
./scripts/install-claude-code.sh ~/facturador-prueba
```

Abre Claude Code en esa carpeta y escribe `/retomar`. Debería ofrecerte el módulo Registro de cambios.

Para ver solo el estado, sin gastar tokens:

```bash
python3 scripts/programa.py estado example
```

```bash
python3 scripts/programa.py validar example
```

`validar` termina en `PASS` con 3 avisos. Dos son normales con módulos pendientes. El tercero es real: el contrato de Empresas pone obligaciones a módulos que no lo leen, y habría que pasarlas a una regla común.

## Qué tener en cuenta

- **El cliente es simulado:** lo interpretó Claude. Sirve para ver el proceso, no como estudio de mercado ni como producto validado.
- **Hay datos sin verificar:** tarifas de WhatsApp, factura electrónica (DIAN), Ley 2300 y plazos legales. El spec los lista como supuestos. No los uses en un proyecto real sin confirmarlos.
- **El kit cambió durante la prueba.** Parte de lo que falló en estas sesiones se corrigió antes de la siguiente, por lo que tu recorrido no será idéntico.
- **Retoques posteriores:** se quitaron rutas del equipo, se volvió a generar la documentación con la versión final y se actualizó el cursor de la sesión.
