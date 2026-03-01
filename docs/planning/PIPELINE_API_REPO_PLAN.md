# Repo bootstrap plan (uv + FastAPI + Dagster + SQLAlchemy + Alembic)

This document is written for **Codex** to build the repository using **CLI tools** (avoid hand-editing config files unless explicitly required).

---

## 0) Tooling assumptions

- Python 3.14
- Package/env manager: **uv**
- API: **FastAPI** (use **FastAPI CLI** for dev server)
- Orchestration: **Dagster** (use **create-dagster** CLI to scaffold)
- ORM: **SQLAlchemy**
- Migrations: **Alembic**
- Quality: **ruff**, **pyright/basedpyright**, **pytest**, **pre-commit**
- Local infra: **docker compose** (Postgres)

---

## 1) Repo structure (target)

```
repo/
  README.md
  pyproject.toml              # managed via uv where possible
  uv.lock

  .gitignore
  .pre-commit-config.yaml
  ruff.toml                   # optional; or use [tool.ruff] in pyproject
  pyrightconfig.json          # optional
  docker-compose.yml
  .env.example

  .github/
    workflows/
      ci.yml

  packages/
    core/
      src/core/
        __init__.py
        config.py             # settings + env parsing
        logging.py
        db/
          __init__.py
          engine.py           # engine/sessionmaker
          base.py             # declarative Base
          models/             # SQLAlchemy models
          migrations/         # alembic env + versions
      tests/

    api/
      src/api/
        __init__.py
        main.py               # FastAPI app
        deps.py               # DI (db session, auth placeholders)
        routers/
          health.py
        schemas/
        services/
      tests/

    pipeline/
      src/pipeline/
        __init__.py
        definitions.py        # Dagster Definitions
        assets/
        resources/            # db, IO managers, clients
      tests/
```

---

## 2) One-time bootstrap commands (Codex must run)

### 2.1 Create repo + uv project
```bash
# Optionally configure repo via git or gh. You will need to probe and decide

# Create uv-managed project (generates pyproject + uv.lock)
uv init --python 3.14
```

### 2.2 Create workspace packages (minimal)
```bash
mkdir -p packages/{core,api,pipeline}
```

> Prefer a **uv workspace** layout. If uv requires editing `pyproject.toml` to register workspace members, do the minimum necessary.

### 2.3 Add dependencies via uv (do not hand-edit pyproject)
```bash
# Core runtime deps
uv add sqlalchemy alembic pydantic pydantic-settings python-dotenv

# API deps
uv add fastapi "uvicorn[standard]"

# Pipeline deps
uv add dagster dagster-webserver

# Dev/test/tooling deps
uv add --dev ruff pytest pytest-cov pre-commit pyright
```

### 2.4 Scaffold Dagster project (use CLI)
Use Dagster's scaffold to create a sane baseline, then move/merge into `packages/pipeline` if needed.
```bash
# Option A: scaffold into temp dir then merge
uv run create-dagster project scaffold_dagster
# Move scaffold_dagster contents into packages/pipeline (preserve src/ layout)
```

If Dagster requires a different CLI invocation in your installed version, use:
```bash
uv run create-dagster --help
```

### 2.5 FastAPI dev server (use FastAPI CLI)
```bash
# Once api/main.py exists (see section 3)
uv run fastapi --help
uv run fastapi dev packages/api/src/api/main.py
```

---

## 3) Minimal code to create (small, deterministic)

### 3.1 `packages/core/src/core/config.py`
- Settings via `pydantic-settings`
- Loads `.env` automatically
- Exposes `DATABASE_URL`

### 3.2 `packages/core/src/core/db/engine.py`
- Create SQLAlchemy engine + SessionLocal
- Provide `get_session()` generator for FastAPI DI

### 3.3 `packages/core/src/core/db/base.py`
- Declarative Base

### 3.4 `packages/api/src/api/main.py`
- Create FastAPI app
- Include router(s)
- Health endpoint

### 3.5 `packages/api/src/api/deps.py`
- `get_db()` yields `Session` using core DB session factory

### 3.6 `packages/pipeline/src/pipeline/definitions.py`
- Minimal Dagster Definitions
- One example asset that reads from DB (via resource) OR writes a simple record

---

## 4) Database + Alembic migrations (use Alembic CLI)

### 4.1 Local Postgres via Docker
Create `docker-compose.yml` with:
- `postgres:16`
- port 5432
- volume for persistence
- env vars for user/pass/db

Run:
```bash
docker compose up -d
```

### 4.2 Initialize Alembic (CLI)
Run from repo root:
```bash
# Initialize alembic in the core package path
uv run alembic init packages/core/src/core/db/migrations
```

Minimal required edits (only if necessary):
- Point `script_location` to `packages/core/src/core/db/migrations`
- Set `sqlalchemy.url` from env (`DATABASE_URL`)

### 4.3 Create first migration (CLI)
After creating at least one SQLAlchemy model and importing it in env.py target metadata:
```bash
uv run alembic revision --autogenerate -m "init"
uv run alembic upgrade head
```

---

## 5) Quality gates (Codex must run before committing)

### 5.1 Ruff
```bash
uv run ruff format .
uv run ruff check . --fix
```

### 5.2 Typecheck
```bash
uv run pyright
```

### 5.3 Tests
```bash
uv run pytest -q
```

### 5.4 Pre-commit
```bash
uv run pre-commit install
uv run pre-commit run -a
```

---

## 6) CI (GitHub Actions) baseline

`ci.yml` should run:
1. `uv sync`
2. `uv run ruff format --check .` (or diff check)
3. `uv run ruff check .`
4. `uv run pyright`
5. `uv run pytest`

---

## 7) Agent steering docs (minimal set)

Create:
- `agent/REPO_MAP.md` (where things go)
- `agent/COMMANDS.md` (canonical commands; copy from sections 2 + 5)
- `agent/BOUNDARIES.md` (no DB calls in routers; migrations via Alembic; shared code only in core)

---

## 8) Canonical commands (single source of truth)

Add a `justfile` or `Makefile` with these targets (Codex may create file directly).
If using a Makefile, it is acceptable to rename `api`/`dagster` to clearer names like `test-api`/`test-dagster` as long as the commands are documented in `agent/COMMANDS.md`.

- `setup`: `uv sync`
- `fmt`: `uv run ruff format .`
- `lint`: `uv run ruff check .`
- `type`: `uv run pyright`
- `test`: `uv run pytest -q`
- `api`: `uv run fastapi dev packages/api/src/api/main.py`
- `dagster`: `uv run dagster dev -f packages/pipeline/src/pipeline/definitions.py`
- `db-up`: `docker compose up -d`
- `migrate`: `uv run alembic upgrade head`

---

## 9) Completion criteria (definition of done)

- `docker compose up -d` brings up Postgres
- `uv run alembic upgrade head` works against local DB
- `uv run fastapi dev ...` serves `/health`
- `uv run dagster dev ...` launches and can materialize at least 1 test asset
- `uv run ruff check .`, `uv run pyright`, `uv run pytest` all pass
