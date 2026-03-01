PYTHONPATH := packages/core/src:packages/api/src:packages/pipeline/src
NVM_DIR ?= $(HOME)/.nvm
NVM_LOAD = if [ -s "$(NVM_DIR)/nvm.sh" ]; then . "$(NVM_DIR)/nvm.sh"; nvm use --silent node >/dev/null; fi

.PHONY: setup fmt lint fmt-lint type test test-api test-dagster db-up migrate

setup:
	uv sync

fmt:
	uv run ruff format .

lint:
	uv run ruff check .

fmt-lint:
	uv run ruff format .
	uv run ruff check . --fix

type:
	uv run pyright

test:
	PYTHONPATH=$(PYTHONPATH) uv run pytest -q

test-api:
	PYTHONPATH=$(PYTHONPATH) uv run fastapi dev packages/api/src/api/main.py

test-dagster:
	PYTHONPATH=$(PYTHONPATH) uv run dagster dev -f packages/pipeline/src/pipeline/definitions.py

db-up:
	docker compose up -d

migrate:
	PYTHONPATH=$(PYTHONPATH) uv run alembic upgrade head
