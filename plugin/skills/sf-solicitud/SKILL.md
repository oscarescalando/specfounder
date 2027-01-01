---
name: sf-solicitud
description: Registra la solicitud original del usuario como trazabilidad de origen. Captura el pedido textual SIN parafrasear, lo normaliza en un prompt SDD y lo aprueba antes de la Visión o del mapeo. Úsala al iniciar una sesión nueva (modo nuevo o nuevo-con-material), antes de sf-vision o sf-brief.
---

# sf-solicitud — La voz del solicitante queda registrada

Problema que resuelve: el agente tiende a reemplazar la voz del solicitante con su interpretación, y no hay línea base entre "lo que se pidió" y lo que el spec dice después. Esta skill fija el **original textual intocable** y el **prompt normalizado aprobado**, de modo que cualquier discusión posterior de alcance tiene un origen citable.

## Pasos (en orden)

1. **Captura el original** según el caso:
   - **Modo A — trajo material escrito** (docs, brief, correos): cópialo LITERAL al registro (recortes de formato permitidos; rewording no).
   - **Modo B — ingreso libre**: pide que cuente lo que quiere con sus palabras y transcríbelo verbatim antes de interpretar nada. Si ya lo contó al empezar, está en el journal (`NOTA · pedido`).
2. **Re-pregunta solo lo ambiguo** — UNA ronda (`S0.Qa{n}`, hasta 4) sobre las ambigüedades reales del pedido; si no dijo el nombre del proyecto (`project_name`), va aquí, con uno propuesto por ti. Nada de alcance nuevo: lo que el agente propone que el usuario no dijo se marca `[inferido]` en el registro, nunca se mezcla con el pedido.
3. **Normaliza** el pedido en un prompt SDD: dominio y subtipo · modo de proyecto · funcionalidades pedidas · resultado esperado · restricciones dichas por el usuario.
4. **Registro de ajustes**: cada diferencia entre el original y el normalizado, con su porqué (parafraseo, orden, término canonizado de CONTEXT).
5. **Aprobación, sola en su turno**: muestra original y normalizado lado a lado y pregunta: "¿Apruebas este registro de solicitud, o corrijo algo?", con tu recomendación: qué conviene mirar antes de decir que sí (lo marcado `[inferido]`). Nada más en ese mensaje: ni el nombre, ni dudas, ni la Visión. Que conteste a la ronda del paso 2 no es aprobarla.
6. **Guarda** `.specfounder/solicitudes/AAAA-MM-DD-slug.md` (formato de `${CLAUDE_PLUGIN_ROOT}/specfounder/persistence/templates/solicitud.template.md`), guarda la línea `SOL ✅` con sf-checkpoint y continúa el flujo: si el proyecto es grande, propón antes `sf-programa`; si no, Visión (`sf-vision`) en modo nuevo, `sf-brief` si trajo material, `sf-map` si es existente.

## Salida

- `.specfounder/solicitudes/AAAA-MM-DD-slug.md` con las 5 secciones del template completas.
- Línea `SOL ✅ · solicitud aprobada → <archivo>` en `journal.md`.

## Paradas

- **Sin aprobación explícita del registro, no continúes** a Visión/mapeo/brief: la trazabilidad sin aprobación es un documento huérfano (estado: `capturada`; el resume la detecta y ofrece retomarla).
- Si el usuario corrige el normalizado, actualiza también el registro de ajustes; el **original nunca se edita**.
- (Opcional, en modo existente con mucho material) verifica la fidelidad del registro con el verificador (`sf-verify`): ¿el normalizado dice algo que el original no dice?
