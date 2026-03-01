# Repo Map

- `packages/core/src/core`: shared settings, logging, and database utilities
- `packages/api/src/api`: FastAPI app, routers, and service layer
- `packages/pipeline/src/pipeline`: Dagster definitions, assets, and resources
- `packages/core/src/core/db/migrations`: Alembic configuration + versions
- `docker-compose.yml`: local Postgres
- `alembic.ini`: Alembic settings
- `justfile`: canonical commands
- `.github/workflows/ci.yml`: CI pipeline
