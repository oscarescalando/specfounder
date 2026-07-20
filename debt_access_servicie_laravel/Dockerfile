# =============================================================================
# Dockerfile — modo PLAIN (sin Octane).
# Imagen PHP 8.4 CLI con las extensiones que requiere el microservicio.
# Arranca con `php artisan serve` en el puerto 8001.
# =============================================================================

FROM php:8.4-cli

# -----------------------------------------------------------------------------
# 1) Dependencias del sistema necesarias para compilar las extensiones de PHP.
#    (build-essential/autoconf sólo se usan durante el build de extensiones.)
# -----------------------------------------------------------------------------
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libonig-dev \
        libxml2-dev \
        libcurl4-openssl-dev \
        libssl-dev \
        libzip-dev \
        unzip \
        git \
        autoconf \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# -----------------------------------------------------------------------------
# 2) Extensiones de PHP.
#    - Se instalan explícitamente: bcmath, pdo_mysql, opcache, pcntl.
#    - ctype, curl, fileinfo, json, mbstring, openssl, tokenizer y xml ya vienen
#      habilitadas en la imagen oficial php:8.4-cli (son extensiones del núcleo).
#    - redis se instala vía pecl.
# -----------------------------------------------------------------------------
RUN docker-php-ext-install -j"$(nproc)" bcmath pdo_mysql opcache pcntl

RUN pecl install redis \
    && docker-php-ext-enable redis

# OPcache optimizado para producción (también ayuda a Octane si se reutiliza).
RUN echo "[opcache]\n\
opcache.enable=1\n\
opcache.enable_cli=1\n\
opcache.memory_consumption=128\n\
opcache.max_accelerated_files=10000\n\
opcache.validate_timestamps=0\n" > /usr/local/etc/php/conf.d/opcache-recommended.ini

# -----------------------------------------------------------------------------
# 3) Composer (desde la imagen oficial).
# -----------------------------------------------------------------------------
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

# -----------------------------------------------------------------------------
# 4) Código de la aplicación. Se copia primero composer.* para aprovechar el
#    caché de capas: si no cambian las dependencias, composer install se cachea.
# -----------------------------------------------------------------------------
WORKDIR /var/www/html

COPY composer.json composer.lock ./
RUN composer install --no-dev --optimize-autoloader --no-interaction --no-scripts

COPY . .

# Descubrimiento de paquetes tras copiar el código de la app.
RUN composer dump-autoload --no-dev --optimize \
    && php artisan package:discover --ansi || true

# -----------------------------------------------------------------------------
# 5) Permisos de storage/bootstrap cache (lo gestiona el entrypoint en runtime,
#    pero dejamos ownership razonable).
# -----------------------------------------------------------------------------
RUN chown -R www-data:www-data /var/www/html/storage /var/www/html/bootstrap/cache || true

EXPOSE 8001

# El entrypoint ejecuta migraciones (si RUN_MIGRATIONS!=0) y luego el CMD.
ENTRYPOINT ["./docker/entrypoint.sh"]
CMD ["php", "artisan", "serve", "--host=0.0.0.0", "--port=8001"]
