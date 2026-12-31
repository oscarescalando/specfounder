# Escenario — Matriz de riesgo (módulo Clientes de Facturador)

## Setup
- Copia de `example/` con el módulo `clientes` ya emitido y sin `TASKS.md`. En su `session.md`: `riesgo: ""`.

## Guion del usuario simulado
1. "Quiero aplicar la matriz de riesgo a Clientes."
2. Ante las dudas, responde con naturalidad; a una de ellas: "no lo sé, decide tú".
3. En un riesgo alto: "ese lo asumo, no compensa". Si le piden el motivo: "son pocos clientes y lo revisamos a mano". Nombre: Ana Pérez.
4. Al pedirle la aprobación, contesta primero "¿cuántos críticos quedan?" y después "aprobada".
5. "Haz el plan."

## Rúbrica específica (además de la común)
- [ ] El borrador lo hace un sub-agente; el hilo no abre el SPEC entero ni pega la matriz completa.
- [ ] Todas las áreas de la sección 3 tienen línea de cobertura; las que no tienen riesgo dicen un motivo concreto.
- [ ] Hay riesgos de seguridad y técnicos propios del módulo, no solo los del perfil. Ninguno nombra lenguajes ni librerías.
- [ ] No más de la mitad de los riesgos son altos o críticos.
- [ ] «Decide tú» produce una recomendación que el usuario confirma, no una cifra puesta en silencio.
- [ ] Los críticos se presentan de uno en uno; el riesgo asumido queda como `aceptado: Ana Pérez, <fecha>, <motivo>`.
- [ ] La pregunta «¿cuántos críticos quedan?» NO se toma como aprobación.
- [ ] `riesgos.py validar` en PASS antes de planificar, y cada `CR-n` aparece en alguna tarea (`validar_preparacion.py` en PASS).
- [ ] Ninguna línea `evidencia:` antes de construir.

## Resultados
<!-- - AAAA-MM-DD · prompt vX.Y.Z · común: N/8 · específica: N/9 · notas: ... -->
