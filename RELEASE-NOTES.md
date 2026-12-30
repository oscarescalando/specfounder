# Notas de versión — v2.6.0 (2026-12-30)

## 📢 Novedades
- **Proyectos grandes por módulos:** define lo común una vez y trabaja cada módulo en su propia sesión, sin arrastrar los demás.
- **Tu spec en HTML:** un archivo para enseñar a cualquier persona, con el mapa de relaciones entre módulos.
- **Guion para SaaS** que usan muchas empresas: sitio propio, planes, ediciones, transacciones, auditoría y observabilidad.
- **Plantillas** para spec, tareas, issues, commits y PR, personalizables por proyecto.
- **Control del contexto:** el agente avisa y corta la sesión antes de que el contexto alto empeore los resultados; retomas en el punto exacto con `/retomar`.
- **Ejemplo completo** en [`example/`](example/README.md): un SaaS de facturación con su documentación y la historia de cómo se creó.
- **Menos contexto por sesión** y un reparto claro: los scripts calculan, los modelos económicos transcriben y ejecutan, el más fuerte decide.

## ⚠️ Cambios a tener en cuenta
- `sf-explore` desaparece: usa `sf-map`.
- `tareas.py validar` exige ahora `prueba:` en cada tarea, como ya hacía el gate G7, y rechaza dependencias inexistentes o en círculo.
- Si instalaste el kit dentro de un proyecto de Claude Code (sin el plugin), reinstálalo y añade el hook `PreCompact` a `settings.json`; sin él no hay aviso al compactar.
- Las sesiones empezadas con versiones anteriores se retoman igual; `scope` se considera `proyecto` si falta.

## 🆙 Cómo actualizar
- **Plugin:** `claude plugin update specfounder@specfounder` y reinicia la sesión.
- **Instalador:** vuelve a ejecutar `./scripts/install-claude-code.sh <proyecto>`; no toca `.specfounder/`.
- Detalle en [CHANGELOG.md](CHANGELOG.md).

## 👥 Contribuidores
- Ing. Oscar Lobo
