# =============================================================================
# Makefile — atajos para los 3 modos de ejecución del microservicio.
#
#   make serve         → plain local (artisan serve, puerto 8001)
#   make octane        → Octane local con swoole (requiere ext-swoole local;
#                        si no la tienes, usa `make docker-octane`)
#   make docker-plain  → contenedor plain + redis + mysql
#   make docker-octane → contenedor octane (swoole) + redis + mysql
#
# Todas las rutas asumen que se ejecuta desde la raíz del proyecto.
# =============================================================================

PHP        := php
ARTISAN    := $(PHP) artisan
HOST       := 0.0.0.0
PORT       := 8001
COMPOSE    := docker compose

.PHONY: serve octane migrate seed conform test docker-plain docker-octane docker-down

# --- Modo plain local --------------------------------------------------------
serve:
	$(ARTISAN) serve --host=$(HOST) --port=$(PORT)

# --- Modo Octane local (swoole) ----------------------------------------------
# Nota: necesita la extensión swoole instalada en el PHP local. Si no la tienes
# (Herd no la trae), levanta Octane dentro de Docker con `make docker-octane`.
octane:
	$(ARTISAN) octane:start --server=swoole --host=$(HOST) --port=$(PORT)

# --- Tareas de aplicación -----------------------------------------------------
migrate:
	$(ARTISAN) migrate

seed:
	$(ARTISAN) db:seed

# Suite de conformidad (paridad con la implementación Python).
conform:
	$(ARTISAN) debt:conform

test:
	$(ARTISAN) config:clear
	$(ARTISAN) test

# --- Docker -------------------------------------------------------------------
docker-plain:
	$(COMPOSE) --profile plain up --build

docker-octane:
	$(COMPOSE) --profile octane up --build

docker-down:
	$(COMPOSE) down
