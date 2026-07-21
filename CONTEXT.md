# CONTEXT — Microservicio de Deuda/Factorización de Contratos

Glosario canónico del dominio del microservicio. Define los términos tal como se usarán en el SPEC
y en los artefactos emitidos, para que humanos y IA compartan significado exacto (igualdad semántica).

## Lenguaje

**Cliente**:
Sujeto titular de la deuda que se consulta; la persona o cuenta a la que pertenece el contrato facturado.
_Evitar_: usuario (reservado para consumidor del servicio), cuenta.

**Contrato** (`contract_id`):
Identificador único de la relación comercial cuyas notas de cobro se consultan. Es la entrada de la consulta.
_Evitar_: servicio (reservado para el microservicio), plan.

**Consumidor (origen)**:
Sistema (interno o externo) que llama al microservicio; cada consumidor posee su propio token, que tiene fecha de vencimiento. Es quien se valida para permitir el acceso.
_Evitar_: cliente (reservado para el titular de la deuda), usuario, caller.

**Nota de cobro** (`payment_note`):
Cada elemento del arreglo que devuelve `getcontractdebt`; representa un monto pendiente por pagar, con su detalle de conceptos y un monto total.
_Evitar_: factura, recibo, cargo.

**Concepto**:
Línea de detalle dentro de una nota de cobro (p. ej. "VNET 1 GIGA", "ALQUILER ONU 3$"); tiene su propio monto y un motivo.
_Evitar_: ítem, línea.

**Motivo** (`concept_motive_id`):
Clave del concepto que vincula con el catálogo `aradial_services`; determina si la nota aplica factor de conversión.
_Evitar_: motive (usar "motivo"), motivo de cobro.

**Tasa del día**:
Valor de la moneda (USD→Bs) vigente para el día en curso; se obtiene de la BD de tasas o, en su defecto, de la API de tasa (fuente BCV).
_Evitar_: exchange, tasa BCV (BCV es la fuente, no el término), cambio.

**Factor de conversión**:
Coeficiente (tasa del catálogo ÷ tasa del día) que, cuando aplica, reescala el monto de la nota y de sus conceptos.
_Evitar_: factor a secas fuera de contexto, índice.

**Monto factorizado**:
Monto resultante de aplicar el factor de conversión al monto original (si no aplica el factor, coincide con el original). Siempre en USD.
_Evitar_: monto ajustado, nuevo monto.

**IGTF**:
Impuesto del 3% (constante 0.03) calculado sobre el monto original y sobre el factorizado.
_Evitar_: impuesto (genérico), "el 3%" fuera de contexto.

**Monto en Bs**:
Monto factorizado expresado en bolívares (monto factorizado × tasa del día).
_Evitar_: Bs (es la unidad), VES (es el código de moneda).

**Monto en Bs base**:
Equivalente en bolívares del monto original usando la tasa que corresponde según aplique o no el factor (tasa del factor o tasa del día).
_Evitar_: monto en Bs original.

---

<!--
Reglas del glosario (recordatorio):
- Solo términos únicos de este proyecto. Nada de conceptos generales de programación.
- Dogmático: un concepto = un término. Elige el mejor y descarta los demás (van en _Evitar_).
- Glosario PURO: sin implementación, sin decisiones técnicas, sin notas de diseño.
- Si un término se usa con dos significados, detener la entrevista y resolver la contradicción.
-->
