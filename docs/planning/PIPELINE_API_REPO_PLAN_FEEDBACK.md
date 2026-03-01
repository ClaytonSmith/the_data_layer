# PIPELINE_API_REPO_PLAN feedback

## Findings (ordered by severity)
- Low: `agent/REPO_MAP.md` lists a `justfile`, but the repo uses a `Makefile` instead. `agent/REPO_MAP.md`
- Low: Tests do not follow the required Given/When/Then structure. `packages/api/tests/test_app.py`, `tests/test_db_fixture.py`

## Approved deviations
- Makefile target names (`test-api`, `test-dagster`) are intentionally renamed from plan’s `api`/`dagster` for clarity. This is acceptable and considered compliant.

## Open questions / unverified items
- I did not validate runtime criteria like `docker compose up -d`, `uv run alembic upgrade head`, `uv run fastapi dev ...`, or `uv run dagster dev ...`.
