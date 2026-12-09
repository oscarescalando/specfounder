# Notas de versión — v2.2.0 (2026-12-09)

## 📢 Novedades
- **El kit se valida solo:** `python3 scripts/validar_kit.py` ejecuta 99 comprobaciones deterministas — versión única, skills con `name` = carpeta y descripción-trigger ≤ 300, enlaces y `references/` sin huérfanas, sub-agentes con `model`/`tools`/`maxTurns`, paridad coordinator↔monolito, EMPEZAR-AQUI al día y topes de tamaño. Y acota lo que se paga en cada turno: **presupuesto always-on ≤ 9,5 KB, verificado** (hoy: 3,5 KB).
- **Catálogo que no se queda viejo:** `python3 scripts/generar_referencia.py` produce `specfounder-v2/REFERENCIA.md` desde el propio kit (skills, agentes con modelo/turnos, comandos, dominios, metodologías, scripts), con `--comprobar` para CI.
- **Medir para optimizar:** `python3 scripts/medir_sesiones.py` resume el costo real en tokens por sesión, sub-agente y fase desde las transcripciones locales de Claude Code.
- **Sub-agentes con presupuesto de turnos:** el instalador fija `maxTurns` (explorador 40 · verificador 40 · emisor 50); ante el tope se acepta el informe parcial con cobertura declarada. Regla nueva de delegación acotada: un sub-agente, una tarea "entrada grande, respuesta pequeña".
- **Jerarquía de coste del conocimiento** (`RENDIMIENTO.md` §8) y **anatomía de skill** (`skills/ANATOMIA.md`): script → skill → sub-agente → always-on; "si añades always-on, recorta otra cosa".
- **Verificación más honesta:** el verificador reporta conteo primero y lo no comprobado nunca sale como verificado; el emisor trabaja por prioridad P1 con el pendiente declarado.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- Sin cambios de comportamiento de sesión: las sesiones v2.1 en curso se retoman igual.
- En Claude Code, re-instala con `./scripts/install-claude-code.sh` para recibir `maxTurns` en los sub-agentes.
- Si mantienes un fork del kit, corre `python3 scripts/validar_kit.py` tras tus cambios — te dice exactamente qué quedó rojo.

## 👥 Contribuidores
- Ing. Oscar Lobo
