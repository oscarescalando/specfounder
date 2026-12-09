# Notas de versión — v2.5.1 (2026-12-09)

## 📢 Novedades
- **Instalar SpecFounder en Claude Code son ahora dos comandos:** el repo trae su manifiesto de marketplace (`.claude-plugin/marketplace.json`) — `claude plugin marketplace add <este-repo>` y `claude plugin install specfounder@specfounder`. Sin scripts de instalación.
- **Plugin probado de punta a punta:** `claude plugin validate` sin errores; el inventario carga 26 skills, 10 agentes y 6 hooks (~2,1k tokens always-on); en un proyecto de prueba, los hooks del plugin alimentaron el tablero (`.specfounder/TABLERO.md`) y `/iniciar` se invocó con el namespace del plugin.
- **Fix de hooks:** `${CLAUDE_PLUGIN_ROOT}` va entre comillas en los 6 hooks del tablero — `claude plugin validate` ya no avisa (una ruta con espacios habría roto el comando).

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- **Si ya instalaste el plugin** (v2.5.0): `claude plugin update specfounder@specfounder` — o nada: los marketplaces locales leen directo de `plugin/`, regenera con `python3 scripts/construir_plugin.py` y recarga la sesión.
- `python3 scripts/validar_kit.py` debe terminar en `PASS` (197 comprobaciones).

## 👥 Contribuidores
- Ing. Oscar Lobo
