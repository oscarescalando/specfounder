# Notas de versión — v2.6.0 (2026-12-30)

## 📢 Novedades
- **Proyectos grandes por módulos:** define lo común una vez y trabaja cada módulo en su propia sesión, sin arrastrar los demás.
- **Tu spec en HTML:** un archivo para enseñar a cualquier persona, con el mapa de relaciones entre módulos.
- **Guion para SaaS** que usan muchas empresas: sitio propio, planes, ediciones, transacciones, auditoría y observabilidad.
- **Plantillas** para spec, tareas, issues, commits y PR, personalizables por proyecto.
- **Menos contexto por sesión** y un reparto claro: los scripts calculan, los modelos económicos transcriben y ejecutan, el más fuerte decide.

## ⚠️ Cambios a tener en cuenta
- `sf-explore` desaparece: usa `sf-map`.
- `tareas.py validar` exige ahora `prueba:` en cada tarea, como ya hacía el gate G7, y rechaza dependencias inexistentes o en círculo.
- Las sesiones empezadas con versiones anteriores se retoman igual; `scope` se considera `proyecto` si falta.

## 🆙 Cómo actualizar
- **Plugin:** `claude plugin update specfounder@specfounder` y reinicia la sesión.
- **Instalador:** vuelve a ejecutar `./scripts/install-claude-code.sh <proyecto>`; no toca `.specfounder/`.
- Detalle en [CHANGELOG.md](CHANGELOG.md).

## 👥 Contribuidores
- Ing. Oscar Lobo
