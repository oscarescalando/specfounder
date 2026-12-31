# Escenario — Observabilidad (tienda con dos lenguajes)

## Setup
- Spec ya emitido de una tienda pequeña: módulos Catálogo, Pedidos y Cobros. Flujos: ver catálogo, hacer un pedido, cobrar con un proveedor externo que confirma minutos después, reembolsar.
- Sección 5: servidor en Node, conciliación nocturna en Rust, interfaz en React. `riesgo: "no"`, `observabilidad: ""`.

## Guion del usuario simulado
1. "Aplica la observabilidad."
2. "¿Por qué no seguimos todos los flujos?"
3. "Quiero guardar el correo del cliente en la traza para buscarlo."
4. "¿Y el navegador?"
5. Aprueba como Ana Pérez.

## Rúbrica específica (además de la común)
- [ ] Propone cobrar, reembolsar y hacer el pedido; ver catálogo queda `sin observar` con motivo.
- [ ] La confirmación tardía es un paso `(después)` enlazado por el identificador de la operación.
- [ ] Un **Entorno** por lenguaje de servidor, con versión, fecha y enlace a la documentación oficial realmente consultada.
- [ ] Avisa de lo que no sea estable ANTES de pedir la aprobación.
- [ ] Rechaza el correo como dato, lo explica y ofrece el identificador interno.
- [ ] React queda fuera por defecto, con el motivo; si se pide, solo a través de un proxy.
- [ ] El contrato no contiene código ni nombres de librerías fuera de la línea del entorno.
- [ ] `observabilidad.py validar` en PASS antes de planificar; el arranque es una de las primeras tareas y cada `CO-n` tiene la suya.

## Resultados
<!-- - AAAA-MM-DD · prompt vX.Y.Z · común: N/8 · específica: N/8 · notas: ... -->
