# Extensión de perfil — SaaS para muchas empresas

> **Complementa a** `software.md` (el `domain` sigue siendo `software`). **Cárgala** cuando un mismo sistema lo usen muchas empresas cliente, cada una con sus usuarios y sus datos; casi siempre junto con el modo programa.
> **Dónde aterriza:** las respuestas son decisiones COMUNES. En modo programa van a `PROGRAMA.md` (ediciones, planes, perfiles y políticas `T-n`); en un spec único, a §2, §5 y §6. Se preguntan una sola vez y cada módulo las hereda.

Guion por rondas (hasta 4 preguntas por ronda, cada una con tu recomendación). Salta lo que el usuario ya dijo. Ids en el journal: `SAAS.R1`…`SAAS.R5`. La columna de recomendación es un punto de partida, no una decisión tomada.

## R1 · Quién usa el sistema
| Pregunta | Recomendación de partida |
|---|---|
| ¿Cómo se llama cada empresa cliente? (un solo término canónico para el glosario: Empresa, Cuenta, Organización…) | Empresa; y otro término para los clientes de esa empresa (Comprador), porque "cliente" acaba significando las dos cosas |
| ¿Una persona puede pertenecer a varias empresas? (p. ej. un contador externo) | Sí: una identidad, una membresía por empresa |
| ¿Qué perfiles trae de serie cada empresa, y puede crear los suyos? | 4-5 de serie; perfiles propios solo en la edición alta |
| ¿Quién administra la plataforma y qué ve de las empresas? | Rol aparte; entrar a los datos de una empresa exige motivo y queda auditado |

## R2 · Aislamiento y sitio propio
| Pregunta | Recomendación de partida |
|---|---|
| ¿Cómo se separan los datos de cada empresa? (columna de empresa · esquema propio · base propia) | Base compartida con columna de empresa e impuesta por la base de datos, no solo por el código. **ADR** |
| ¿Qué dirección propia recibe la empresa al registrarse? (`empresa.dominio` · `dominio/empresa` · dominio suyo) | Subdominio; dominio suyo como extra de un plan alto. **ADR** |
| ¿Qué pasa con ese nombre? (formato, reservados como `admin` o `api`, choque, cambio posterior) | Minúsculas, números y guiones; lista de reservados; al cambiar, el anterior redirige 90 días |
| ¿Qué ocurre al registrarse, paso a paso, y si un paso falla a medias? | Alta repetible sin duplicar: cada paso se puede reintentar; la empresa no queda visible hasta terminar |

## R3 · Ediciones y planes
Son dos cosas distintas: la **edición** decide qué módulos existen (para qué uso es); el **plan** decide cuánto se puede usar y cuánto cuesta.

| Pregunta | Recomendación de partida |
|---|---|
| ¿Qué distingue a cada edición y qué módulos incluye? | Una tabla módulo × edición, sin código distinto por edición: un solo sistema que activa o no |
| ¿Qué limita cada plan? (usuarios, documentos al mes, sucursales, almacenamiento) | 2-3 límites fáciles de entender |
| ¿Qué pasa al llegar al límite, al bajar de plan o al no pagar? | Avisar antes; bloquear lo nuevo, nunca la consulta de lo existente; gracia y después solo lectura |
| ¿Hay prueba gratis? ¿Quién cobra y cómo se factura la suscripción? | Pasarela externa; sus avisos se procesan una sola vez aunque lleguen repetidos |

## R4 · Transacciones y documentos
| Pregunta | Recomendación de partida |
|---|---|
| ¿Qué operaciones deben completarse enteras o no ocurrir? (emitir factura = numerar + descontar existencias + registrar deuda) | Lista explícita, cada una con su módulo dueño. **ADR** si cruza módulos por eventos |
| ¿Qué pasa si se repite un envío? (doble clic, reintento, red caída) | Cada operación de dinero lleva una clave única y se aplica una vez |
| ¿Qué documentos no se modifican ni se borran nunca? | Los emitidos: se corrigen con otro documento (nota de crédito) |
| ¿Cómo se numeran, y qué moneda y redondeo se usan? | Numeración por empresa y serie, sin huecos; importes decimales exactos con la moneda guardada en cada documento |

## R5 · Operación y obligaciones
| Pregunta | Recomendación de partida |
|---|---|
| ¿Qué acciones quedan auditadas, quién las consulta y cuánto se conservan? | Quién, qué, cuándo, antes y después; en dinero, permisos y configuración; no editable |
| ¿Qué hay que poder ver cuando algo va mal? | Registros, métricas y trazas con el id de la empresa y de la operación; alertas sobre lo que el usuario nota (emitir, cobrar, entrar) |
| ¿Qué exige la normativa fiscal de cada país donde se usará? | Regla como módulo o configuración por país. **Lo confirma un asesor fiscal**, no el agente: queda como supuesto hasta entonces |
| ¿De quién son los datos al irse una empresa? (exportar, conservar, borrar, respaldos) | Exportación completa por su cuenta; plazo de conservación legal y después borrado |

## Módulos que suelen olvidarse
Al proponer la lista de módulos, comprueba si están o si quedan fuera de alcance de forma explícita: empresas y sitio propio · identidad y perfiles · suscripción y límites · auditoría · notificaciones · importación de datos iniciales · panel interno de la plataforma · API o avisos a otros sistemas.

## Criterios de éxito típicos
Una empresa nueva emite su primera factura en menos de 15 minutos desde el registro · ninguna prueba automática consigue leer datos de otra empresa · repetir cualquier envío no duplica importes · el cambio de plan se aplica sin intervención humana.
