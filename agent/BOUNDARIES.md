# Boundaries

- API routers should not touch the database directly; use services or deps.
- Database schema changes must go through Alembic migrations.
- Shared logic belongs in `packages/core` only.
