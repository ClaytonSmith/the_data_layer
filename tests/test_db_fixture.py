from core.db.models import Example
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session


def test_db_engine_fixture_applies_schema(db_engine: Engine) -> None:
    with Session(db_engine) as session:
        result = session.execute(select(Example))
        assert result.first() is None


def test_db_engine_can_write_and_read(db_engine: Engine) -> None:
    with Session(db_engine) as session:
        record = Example(name="hello")
        session.add(record)
        session.commit()

        result = session.execute(select(Example).where(Example.name == "hello"))
        fetched = result.scalar_one()

        assert fetched.id is not None
        assert fetched.name == "hello"
