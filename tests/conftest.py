from __future__ import annotations

import shutil
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from py_pglite import PGliteConfig
from py_pglite.sqlalchemy import SQLAlchemyPGliteManager
from sqlalchemy import Engine, text


def _truncate_all_tables(engine: Engine) -> None:
    with engine.connect() as conn:
        result = conn.execute(
            text(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
                """
            )
        )
        table_names = [row[0] for row in result if row[0] != "alembic_version"]

        if table_names:
            conn.execute(text("SET session_replication_role = replica;"))
            for table_name in table_names:
                conn.execute(text(f'TRUNCATE TABLE "{table_name}" RESTART IDENTITY CASCADE;'))
            conn.execute(text("SET session_replication_role = DEFAULT;"))
        conn.commit()


@pytest.fixture(scope="session")
def pglite_manager() -> Iterator[SQLAlchemyPGliteManager]:
    if shutil.which("npm") is None:
        pytest.fail("py-pglite requires npm; install Node.js or ensure npm is on PATH")

    manager = SQLAlchemyPGliteManager(PGliteConfig())
    manager.start()

    if not manager.wait_for_ready():
        raise RuntimeError("Failed to start PGlite database")

    engine = manager.get_engine()
    alembic_cfg = Config("alembic.ini")
    with engine.connect() as connection:
        alembic_cfg.attributes["connection"] = connection
        command.upgrade(alembic_cfg, "head")

    try:
        yield manager
    finally:
        manager.stop()


@pytest.fixture()
def db_engine(pglite_manager: SQLAlchemyPGliteManager) -> Iterator[Engine]:
    engine = pglite_manager.get_engine()
    _truncate_all_tables(engine)
    yield engine
