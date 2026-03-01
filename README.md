# The Data Layer

Minimal monorepo for a FastAPI service, Dagster pipeline, and shared core utilities.

## Quickstart

1. `uv sync`
2. `cp .env.example .env`
3. `docker compose up -d`
4. `uv run alembic upgrade head`
5. `uv run fastapi dev packages/api/src/api/main.py`
6. `uv run dagster dev -f packages/pipeline/src/pipeline/definitions.py`

## Canonical Commands

See `agent/COMMANDS.md` or run via `justfile` targets.

## Testing Notes

Tests use `py-pglite`, which starts a Node-based PGlite (WASM Postgres) instance.
Install Node.js (see `.node-version`), and the first test run will install the
required npm dependencies automatically.
