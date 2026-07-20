# debt_access_servicie — tareas comunes. Uso: make <target>
PY      ?= .venv/bin/python
PIP     ?= .venv/bin/pip
ALEMBIC ?= .venv/bin/alembic
VENV    ?= .venv
HOST    ?= 0.0.0.0
PORT    ?= 8000

.PHONY: venv install install-dev migrate seed run run-dev test test-unit test-int conform probe token-create token-renew token-revoke docker-up docker-down lint fmt clean

venv:
	python3 -m venv $(VENV)

install:
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

install-dev:
	$(PIP) install -U pip
	$(PIP) install -r requirements-dev.txt

migrate:
	$(ALEMBIC) upgrade head

seed:
	$(PY) scripts/seed_tokens.py

# --- Gestión de tokens por CLI ---------------------------------------------
# Uso:  make token-create  ARGS="internal-svc --days 365"
#       make token-renew   ARGS="<id> --days 10"
#       make token-revoke  ARGS="<id>" | ARGS="<id> --force"
# (o llama directo al script: python scripts/create_token.py --help)
token-create:
	$(PY) scripts/create_token.py $(ARGS)

token-renew:
	$(PY) scripts/renew_token.py $(ARGS)

token-revoke:
	$(PY) scripts/revoke_token.py $(ARGS)

run:
	$(VENV)/bin/uvicorn app.main:app --host $(HOST) --port $(PORT)

run-dev:
	$(VENV)/bin/uvicorn app.main:app --reload --host $(HOST) --port $(PORT)

test:
	$(VENV)/bin/pytest -q

test-unit:
	$(VENV)/bin/pytest tests/unit -q

test-int:
	$(VENV)/bin/pytest tests/integration -q

conform:
	$(PY) conformance/run.py

probe:
	$(PY) scripts/probe_api.py

docker-up:
	docker compose up --build

docker-down:
	docker compose down

lint:
	$(VENV)/bin/ruff check app tests

fmt:
	$(VENV)/bin/ruff format app tests

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache
