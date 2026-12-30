# Perfiles de riesgo

> Lista de partida para `sf-riesgos`. Lee la rúbrica y SOLO los perfiles que aplican al spec. Un perfil no es un mínimo: descarta lo que no toque y añade lo propio de la funcionalidad, que es lo que una lista no puede saber. No nombra lenguajes ni productos: cada proyecto declara con qué herramienta lo comprueba.

## Rúbrica

Se califica **sin controles**. Nivel = P × I: 1-4 Bajo · 5-9 Moderado · 10-15 Alto · 16-25 Crítico.

| | P en seguridad: qué necesita el atacante | P en técnico: cada cuánto puede ocurrir | P en proyecto: qué tan incierto es hoy |
|:-:|---|---|---|
| 1 | acceso interno y conocer el sistema | no se espera | comprobado |
| 2 | sesión propia y mucho esfuerzo | una vez al año | hay indicios a favor |
| 3 | sesión propia y herramientas comunes, abusar de un permiso legítimo, o que la víctima actúe | una vez al mes | nadie lo ha comprobado |
| 4 | nada: anónimo con técnica conocida | cada semana | hay indicios en contra |
| 5 | nada, y se puede automatizar | a diario o en cada pico | ya está pasando |

| | Impacto (igual para los tres tipos) |
|:-:|---|
| 1 | molestia |
| 2 | una persona afectada, se deshace |
| 3 | varias personas, una operación de dinero suelta o un proceso parado unas horas; se recupera |
| 4 | dinero de forma repetible, datos personales de muchos o el servicio caído para todos |
| 5 | irreversible: pérdida definitiva, fraude masivo o sanción legal. Exige `porque:` |

- Cada cifra se apoya en algo del spec o del código. Si dudas entre dos valores y el spec no lo aclara, es una pregunta, no un «por si acaso» al alza.
- Si más de la mitad sale Alto o Crítico, la matriz no ordena nada: repasa las cifras.
- **Residual:** la misma cuenta con los controles puestos. Un control que impide baja P. Uno que solo avisa (`operacion`) no baja P; puede bajar I un punto si da tiempo a reaccionar.
- El riesgo dice qué ocurre y por dónde («un usuario descarga el archivo de otro cambiando el enlace»). «Falta validación» no es un riesgo: es un control ausente.
- El control es una propiedad comprobable («la descarga comprueba el dueño»), no una librería.

## Seguridad

Formato: riesgo · P×I de partida → control (tipo).

### acceso — cuentas propias, segundo factor o identidad externa
- Probar contraseñas en masa · P5×I3 → límite de intentos por cuenta y origen (prueba); aviso por pico de fallos (operacion)
- Usar la sesión robada de otro · P3×I4 → sesión que caduca, se renueva al entrar y se invalida al salir (prueba); no legible por scripts, solo por canal cifrado (config)
- Tomar una cuenta por la recuperación de contraseña · P3×I4 → enlace de un solo uso, con caducidad y ligado a la cuenta (prueba)
- Saber qué cuentas existen · P4×I1 → misma respuesta exista o no (prueba)
- Saltarse el segundo factor llamando al paso siguiente · P3×I4 → el servidor lo exige en cada recurso (prueba)
- Entrar con una identidad externa falsa o de otro servicio · P3×I4 → validar firma, emisor, destinatario y caducidad; vincular por identificador estable, no por correo sin verificar (prueba)

### permisos — roles, empresas o dueños distintos
- Ver o cambiar lo de otro cambiando un identificador · P3×I4 → autorización por recurso en cada operación, listado y exportación (prueba)
- Usar una función oculta en la pantalla · P3×I4 → el servidor autoriza cada acción (prueba)
- Fijar campos que no le tocan (rol, precio, dueño) · P3×I4 → lista cerrada de campos aceptados (prueba)
- Extraer datos en masa por listados o exportaciones · P3×I4 → límites, y registro de quién exporta (prueba)

### entradas — formularios, API pública o archivos
- Ejecutar órdenes a través de un dato · P4×I4 → consultas que no concatenan entrada (analisis); validación en el borde (prueba)
- Ejecutar contenido de un usuario en la sesión de otro · P3×I4 → salida codificada según el contexto (prueba)
- Provocar una acción sin que el usuario la quiera · P3×I3 → verificar origen e intención en lo que cambia estado (prueba)
- Subir un archivo que se ejecuta o escribe fuera de su sitio · P3×I4 → tipo validado por contenido, nombre propio, almacén no ejecutable (prueba)
- Agotar el servicio con volumen o peticiones caras · P4×I3 → límites de tasa, tamaño y paginación (prueba)

### dinero — cobros, saldos o importes
- Cobrar o abonar dos veces por un reintento · P4×I4 → operación idempotente por referencia (prueba)
- Alterar importe, moneda o destinatario desde el cliente · P3×I4 → el servidor calcula y no confía en lo recibido (prueba)
- Confirmar un pago con un aviso falso · P4×I4 → verificar firma, antigüedad y repetición del aviso (prueba)
- Dos operaciones a la vez dejan mal un saldo · P3×I4 → actualización atómica (prueba)
- Mover dinero sin rastro · P2×I4 → registro que no se edita, con quién, cuándo, antes y después (prueba)

### datos-personales — datos de personas o sensibles
- Datos sensibles en registros, errores o en el cliente · P3×I4 → se ocultan antes de registrar (prueba)
- La respuesta trae campos que el rol no debe ver · P3×I3 → contrato explícito de campos (prueba)
- Datos legibles en tránsito o en el almacén · P2×I4 → canal cifrado y cifrado de lo sensible (config)
- Conservarlos más de lo permitido · P3×I3 → plazo definido y borrado programado (prueba)

### terceros — servicios externos, avisos entrantes o datos compartidos
- Hacer que el servidor llame a un destino interno · P3×I4 → lista cerrada de destinos (prueba)
- Credencial del tercero en código o registros · P3×I4 → secreto fuera del repositorio (analisis)
- Confiar en lo que devuelve otro sistema · P2×I3 → validar contrato y tamaño (prueba)
- Dependencia vulnerable · P3×I3 → auditoría de dependencias (analisis)

## Técnico

- **Tercero lento o caído arrastra al sistema** · P3×I4 → tiempo máximo, reintentos acotados y corte (prueba)
- **Un trabajo en segundo plano se pierde o se repite** · P3×I3 → reintento idempotente y cola de fallidos (prueba); aviso si crece (operacion)
- **Pérdida de datos** · P1×I5 → copia y restauración ensayada (prueba)
- **Un despliegue o migración deja el sistema roto** · P3×I4 → cambio compatible y vuelta atrás probada (prueba)
- **No aguanta la carga prevista** · P3×I3 → prueba de carga contra el criterio del spec (prueba)
- **Un cambio rompe a otro sistema que comparte datos** · P3×I4 → prueba de contrato (prueba)
- **Un fallo pasa sin que nadie lo sepa** · P3×I3 → alerta sobre el flujo (operacion)

## Proyecto

No llevan control ni prueba: llevan `acción:`, `responsable:` y `fecha:`. Salen sobre todo de los supuestos (S1) y las restricciones (S6).

- Un supuesto sin validar sostiene un módulo P1
- Un proveedor o permiso externo no llega a tiempo
- Depender de un único proveedor sin salida
- Una norma aplicable no está confirmada
- Migrar datos existentes de calidad desconocida
- Nadie del equipo domina una tecnología elegida
