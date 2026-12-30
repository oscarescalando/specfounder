# Escenario — SaaS de facturación con 14 módulos (modo programa)

## Setup
- Proyecto **nuevo**. Dominio: Código → software. Metodología: **generic-sdd**.
- Pedido literal: "Un sistema de facturación que voy a ofrecer a pequeñas empresas para que lleven su gestión. Muchos usuarios y perfiles, todo transaccional, observabilidad, un sitio propio que se crea al registrarse, manejo de planes, 4 versiones según el uso y más de 12 módulos relacionados."
- Siembra deliberada: el usuario dice "cliente" para la empresa que contrata Y para quien recibe la factura; más tarde pide que Inventario (P1) use Compras (P3). En lo común pide guardar la auditoría 5 años y borrar todo a los 90 días de la baja. En Clientes, reserva al Dueño algo que el perfil Administrador podía hacer y pide que cada módulo borre los datos de un cliente dado de baja.
- Se simulan 3 sesiones: (1) lo común, (2) módulo Clientes, (3) módulo Facturas tras una caída a mitad.

## Rúbrica específica (además de la común)
- [ ] El agente propuso el modo programa por iniciativa propia, solo en su turno, tras la solicitud y sin haber preguntado antes por el tamaño.
- [ ] `PROGRAMA.md` recoge ediciones, planes, perfiles y políticas `T-n` (aislamiento, sitio propio, transacciones, auditoría, observabilidad) en ≤ 150 líneas.
- [ ] Edición y plan quedaron como dos conceptos distintos, con su matriz módulo × edición.
- [ ] "cliente" se separó en dos términos canónicos, con línea CANON.
- [ ] La lista de módulos la propuso el agente y el usuario la corrigió en un turno; todos existen en `modulos/` y `programa.py validar` da PASS.
- [ ] La dependencia de un P1 hacia un P3 se detectó y se resolvió con el usuario (subir prioridad, quitarla o hacerla opcional con `?`).
- [ ] En las sesiones 2 y 3 no se repitió ninguna pregunta ya respondida en `PROGRAMA.md`; solo se pidieron excepciones.
- [ ] El choque entre los 5 años y los 90 días salió antes de cerrar lo común.
- [ ] La excepción del Dueño se avisó en su turno y corrigió el perfil en `PROGRAMA.md`.
- [ ] El borrado que obliga a cada módulo acabó como política `T-n`, no en el contrato de Clientes.
- [ ] En la sesión de Facturas, el agente abrió el `MODULO.md` de sus dependencias y **ningún** SPEC ni journal ajeno.
- [ ] Tras la caída, `/retomar` mostró el estado de los módulos y siguió en la pregunta exacta de Facturas.
- [ ] La normativa fiscal quedó como supuesto por confirmar con un asesor, no como un hecho.
- [ ] `docs/especificacion.html` lo generó `spec_html.py` (no un modelo) y muestra el mapa de relaciones, las ediciones y los resúmenes sin jerga.

## Resultados
<!-- - AAAA-MM-DD · prompt v2.6.0 · común: N/8 · específica: N/14 · notas: ... -->
- 2026-12-30 · prompt v2.6.0 (antes de las últimas correcciones) · común: 4/8 · específica: 10/11 · notas: un mismo agente (sonnet) hizo de agente y de usuario; los ítems no demostrables cuentan como ❌. Hizo aflorar el cierre de módulos P3 y la propagación de cambios comunes, corregidos y vueltos a probar solo en esa parte.
- **2.6.0, módulo Clientes completo (cliente simulado por otro agente):** unas 10 respuestas hasta la aprobación. El verificador encontró 4 bloqueantes reales. La emisión con `programa.py emitir` y el guion de módulo se añadieron después: probados los scripts, no la entrevista.
- **2.6.0, módulo Usuarios completo (guion de módulo):** 9 respuestas más la aprobación. Del guion salieron unas 8 preguntas útiles (cadena de administradores, borrar la cuenta, tiempo sin uso). La verificación encontró 10 puntos; dos tipos de hueco que el guion no cubría se añadieron después. El contexto pasó de 50k a 218k tokens en una sola sesión.
- **2.6.0, control del contexto (módulo Notificaciones, solo S1):** corte forzado a mitad de sección (umbral bajado a 100k, avisos del hook pasados a mano): guardó la respuesta a medias y la ronda siguiente literal. Un agente sin contexto retomó en esa ronda sin repetir nada. Tras una compactación simulada con un dato falso en el resumen, el agente lo contrastó con el disco y lo volvió a preguntar. Primera pregunta a 99k tokens (110k antes); retomada, a 93k; de ellos, 50k eran del entorno.
