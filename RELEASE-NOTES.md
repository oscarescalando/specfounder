# Notas de versión — v2.5.3 (2026-12-11)

## 📢 Novedades
- **Comandos `/iniciar`, `/retomar` y `/ayuda` arreglados para la instalación por plugin:** apuntaban a `specfounder-v2/…` y `AYUDA.md` del proyecto (instalación antigua por carpeta), que no existen en el paquete del plugin. Ahora leen primero del paquete (`../specfounder/…`, `../AYUDA.md`) y mantienen el fallback a la carpeta del instalador. El plugin empaqueta `AYUDA.md`.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- **Si ya instalaste el plugin** (v2.5.1): `claude plugin update specfounder@specfounder` — o nada: los marketplaces locales leen directo de `plugin/`, regenera con `python3 scripts/construir_plugin.py` y recarga la sesión.
- `python3 scripts/validar_kit.py` debe terminar en `PASS`.

## 👥 Contribuidores
- Ing. Oscar Lobo
