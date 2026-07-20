#!/usr/bin/env bash
# =============================================================================
# docker/entrypoint.sh
# Punto de entrada común para los modos plain y octane.
#   - Ejecuta migraciones de la BD propia (tokens) salvo RUN_MIGRATIONS=0.
#   - Delega luego al CMD del contenedor (artisan serve u octane:start).
# =============================================================================
set -e

echo "[entrypoint] Modo: ${CONTAINER_MODE:-plain} | PHP $(php -v | head -n1)"

# --- Migraciones (opt-out con RUN_MIGRATIONS=0) ------------------------------
# Sólo migran las tablas de la BD propia (debt_access_servicie_laravel). Las BD
# externas (mivnet4, caja_v2) son de sólo lectura y se exponen vía el host.
if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
    echo "[entrypoint] Ejecutando migraciones (DB_HOST=${DB_HOST:-127.0.0.1})..."
    # --force evita la pregunta interactiva en entornos productivos.
    php artisan migrate --force || {
        echo "[entrypoint] Aviso: 'php artisan migrate' falló (¿la BD aún no está lista?). Se continúa con el arranque."
    }
else
    echo "[entrypoint] Migraciones deshabilitadas (RUN_MIGRATIONS=0)."
fi

# --- Arranque del proceso principal ------------------------------------------
exec "$@"
