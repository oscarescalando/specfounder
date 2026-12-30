---
name: sf-capacidad
description: Inventaría la capacidad de verificación del proyecto destino — tests, typecheck, lint, CI — con capacidad.py y fija con qué comando se verificará cada tarea. Úsala al empezar a implementar o cuando cambia el stack; sin capacidad declarada, sf-implementar no sabe cuándo una tarea está hecha.
---

# sf-capacidad — ¿Cómo se verifica algo AQUÍ?

Antes de implementar hay que saber con qué se demuestra que algo funciona. Lo responde un script (0 tokens); lo que falta se pacta contigo, no se inventa.

## Pasos (en orden)
1. **Inventario:** `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/capacidad.py" inventario` (o `python3 .specfounder/scripts/capacidad.py inventario` en hosts sin Claude Code). Detecta git, runners de test, typecheck, linters y CI por sus manifiestos — no ejecuta nada.
2. **Fija el registro:** `capacidad.py guardar` escribe `.specfounder/CAPACIDAD.md`. Las skills de implementación lo consultan; regenéralo cuando el stack cambie (no lo editas a mano).
3. **Pacta la verificación (solo si falta):** sin comando de tests declarado, pregunta UNA vez: verificar por lectura/revisión o añadir la infraestructura mínima de tests como primera tarea del plan. La respuesta va sola en su turno y queda en el journal (NOTA `verificacion: <modo>`).
4. **Propaga:** el comando de verificación único (`capacidad.py verificar`) es el que sf-implementar/sf-implementar-fase corren tras cada tarea y sf-revisar usa como base del diff.

## Salida
CAPACIDAD.md + una línea: `verificación: <comando único>` o `verificación: por lectura (pactada)`.

## Paradas
- El proyecto no es git ni tiene ningún manifiesto (script vacío) → es un hallazgo, no un error: dilo y pregunta cómo se verifica allí.
- El comando declarado falla al ejecutarse (dependencias sin instalar) → no lo "arregles" instalando globalmente: repórtalo y propón el paso de setup como tarea.
