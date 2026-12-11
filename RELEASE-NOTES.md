# Notas de versión — v2.5.2 (2026-12-11)

## 📢 Novedades
- **Umbral de corte por fase desacoplado del modelo:** la regla de corte ya no dice "el límite del modelo (~150k tokens)" — ahora apunta al umbral de corte del entorno (el ⚠ del tablero lo marca). `tablero.py` acepta `SPECFOUNDER_UMBRAL_CONTEXTO` para ajustarlo; el defecto sigue siendo 150k tokens (modelos de contexto 200k).
- **En hosts de 1M de contexto** (Claude Fable 5.2, Opus 5.5, Sonnet 5.5), exporta `SPECFOUNDER_UMBRAL_CONTEXTO` con el valor que prefieras para que el corte por fase no dispare antes de tiempo.

## 🆙 Cómo actualizar
- `git pull` y revisa los cambios en [CHANGELOG.md](CHANGELOG.md).
- **Si ya instalaste el plugin** (v2.5.1): `claude plugin update specfounder@specfounder` — o nada: los marketplaces locales leen directo de `plugin/`, regenera con `python3 scripts/construir_plugin.py` y recarga la sesión.
- `python3 scripts/validar_kit.py` debe terminar en `PASS`.

## 👥 Contribuidores
- Ing. Oscar Lobo
