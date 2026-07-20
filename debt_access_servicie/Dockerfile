# syntax=docker/dockerfile:1
# ============================================================================
# debt_access_servicie — imagen de runtime (FastAPI/uvicorn bajo gunicorn)
# ============================================================================
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Deps de sistema: no necesitamos cliente MySQL nativo (usamos drivers Python
# pymysql/aiomysql). Instalamos ca-certificates por si la API externa usa TLS.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) Instala dependencias primero (capa cacheada)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 2) Copia el código y los recursos de ops
COPY app/        ./app/
COPY migrations/ ./migrations/
COPY conformance/ ./conformance/
COPY scripts/    ./scripts/
COPY alembic.ini ./

EXPOSE 8000

# Entrypoint: aplica migraciones (best-effort) y luego exec el CMD real.
# Para sólo migrar:  docker compose run --rm app alembic upgrade head
# Para shell:        docker compose run --rm app sh
RUN printf '#!/bin/sh\nset -e\necho "[entrypoint] alembic upgrade head ..."\nalembic upgrade head || echo "[entrypoint] migración omitida (¿DB no listo?)"\nexec "$@"\n' \
        > /usr/local/bin/app-entrypoint.sh \
    && chmod +x /usr/local/bin/app-entrypoint.sh

ENTRYPOINT ["app-entrypoint.sh"]
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-w", "4", "-b", "0.0.0.0:8000", "app.main:app"]
