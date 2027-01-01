---
name: sf-riesgos
description: Matriz de riesgo opcional sobre un spec ya emitido — seguridad, fallos técnicos y riesgos del proyecto, con controles que pasan a tareas. Úsala cuando el usuario acepta aplicarla tras emitir, o la pide para un proyecto o funcionalidad.
---

# sf-riesgos — Qué puede salir mal, antes de construirlo

Convierte el spec en riesgos calificados, controles comprobables y tareas. Es opcional y va siempre después de la definición. Tú decides con el usuario; el borrador lo escribe un sub-agente y las cuentas, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/riesgos.py"` (en un módulo, añade su carpeta como RUTA).

## Pasos (en orden)
1. **Alcance.** Sin spec emitido, para. Proyecto nuevo: todo el spec. Existente: spec y código. Funcionalidad nueva: solo lo que cambia; lo demás no se toca. Guarda `riesgo: si` (sf-checkpoint). El archivo es `RIESGOS.md`, junto al `session.md` de ese alcance.
2. **Perfiles.** Elige por lo que dice el spec: acceso, permisos, entradas, dinero, datos-personales, terceros. Técnico y Proyecto van siempre.
3. **Borrador.** Lanza UN sub-agente `sf-analista-riesgos` con alcance, rutas y perfiles (proceso en `${CLAUDE_PLUGIN_ROOT}/specfounder/agents/analista-riesgos.md`; sin sub-agentes, síguelo en el hilo). No leas tú el spec ni la matriz entera.
4. **Dudas.** Resuélvelas con el usuario en rondas de hasta 4. Si una cambia el spec, corrígelo y reemite antes de seguir: la matriz nunca contradice al spec.
5. **Refutación, solo si hay críticos o altos.** Un `sf-verifier` en modo riesgos sobre esas líneas. Corrige lo que demuestre.
6. **Decisión del usuario.** `riesgos.py calcular` muestra la matriz ordenada por tipo.
   - Críticos: de uno en uno, con su control y en cuánto queda. Cada uno en su turno.
   - Altos: juntos, en un turno. Moderados: juntos. Bajos: solo se informan.
   - No mitigar uno es decisión del usuario: `aceptado: Nombre, AAAA-MM-DD, motivo`, con sus palabras.
7. **Aprobación**, sola en su turno. Escribe `Aprobada: Nombre, AAAA-MM-DD`, con responsable y fecha en cada riesgo de proyecto, y ejecuta `riesgos.py validar` hasta PASS. Línea NOTA en el journal con el recuento.
8. **Sigue** con `sf-observabilidad` si también se eligió (los controles `operacion` le dicen qué vigilar) y después `sf-plan`, que lleva cada `CR-n` a una tarea.

## Durante y después de construir
- Cada control probado: `riesgos.py verificar CR-n --comando "<cmd>" --resultado "<salida real>"`. Lo hace `sf-implementar`.
- Al terminar: `riesgos.py cerrar`. Críticos, con todos sus controles probados; altos, con al menos uno.

## Salida
`RIESGOS · <c>/<a>/<m>/<b> · aprobada por <nombre>` y los aceptados sin mitigar, si los hay.

## Paradas
- El usuario no quiere seguir: `riesgo: "no"` y continúa con el plan. No insistas.
- Nada que proteger: la matriz queda solo con la cobertura y sus motivos. No inventes riesgos.
- En modo programa, un riesgo que cruza módulos se anota en el módulo que construye su control. Si obliga a los demás, es una política T-n: aplícala con `sf-programa`.
- Nunca apruebes, aceptes ni des por probado algo tú mismo.
