from __future__ import annotations

from collections.abc import Generator

from core.db.engine import get_session
from sqlalchemy.orm import Session


def get_db() -> Generator[Session, None, None]:
    yield from get_session()
