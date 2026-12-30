---
name: sf-resume
description: Recupera una sesión SpecFounder interrumpida. Úsala al activar el agente para detectar .specfounder/session.md, mostrar un resumen de lo realizado y retomar exactamente donde quedó, sin repetir preguntas.
---

# sf-resume — Retomar donde quedó

1. ¿Existe `.specfounder/session.md`? No → sesión nueva (selección del coordinator). ¿Existe `PROGRAMA.md`? → sigue con `sf-programa`, que elige el módulo; los pasos de abajo se aplican a la carpeta de ese módulo, sin leer la sesión ni el journal de la raíz (salvo que lo común siga a medias). Si ese módulo aún no se ha abierto, resume el programa en 3 líneas y empieza por su `S1.LOTE`.
2. Carga `session.md`, las **últimas ~15 líneas** de `journal.md` y `CONTEXT.draft.md`. SPEC y SYSTEM-MAP, solo si la fase los usa. En modo programa, solo lo que liste `programa.py cargar <id>`. Nada más «por si acaso»: plantillas, STATE-SCHEMA y guías, cuando su paso las pida.
3. Muestra:

```
🔄 Sesión recuperada — "<project_name>" (<domain> · <methodology> · <project_mode>)
Progreso: <✅ / ⏳ / ⬜ por sección, con la etiqueta del perfil>
Glosario: <n> términos · ADRs: <n>
Última decisión: <última línea de decisión del journal>
Ramas abiertas: <lista o "ninguna">
▶️ Retomo aquí: <Siguiente acción>
```

4. En el mismo turno, formula exactamente esa pregunta. Nunca repitas un id que ya esté en el journal.
5. Si cayó a mitad de sección, reconstruye lo respondido desde las líneas del journal de esa sección.

**Casos raros.** Sin `journal.md` (sesión v2.0): créalo con el log, las contradicciones y las notas del `session.md` antiguo, y reescribe este en su forma mínima. En chat puro: pide al usuario los bloques que guardó.
