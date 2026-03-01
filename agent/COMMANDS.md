# Canonical Commands

- `uv sync`
- `uv run ruff format .`
- `uv run ruff check .`
- `uv run pyright`
- `PYTHONPATH=packages/core/src:packages/api/src:packages/pipeline/src uv run pytest -q`
- `PYTHONPATH=packages/core/src:packages/api/src:packages/pipeline/src uv run fastapi dev packages/api/src/api/main.py`
- `PYTHONPATH=packages/core/src:packages/api/src:packages/pipeline/src uv run dagster dev -f packages/pipeline/src/pipeline/definitions.py`
- `docker compose up -d`
- `PYTHONPATH=packages/core/src:packages/api/src:packages/pipeline/src uv run alembic upgrade head`
