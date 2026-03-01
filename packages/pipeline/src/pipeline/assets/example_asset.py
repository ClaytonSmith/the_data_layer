from __future__ import annotations

from dagster import AssetExecutionContext, asset
from sqlalchemy import text

from pipeline.resources.db import DatabaseResource


@asset
def example_count(context: AssetExecutionContext, db: DatabaseResource) -> int:
    with db.get_engine().connect() as connection:
        result = connection.execute(text("select count(*) from examples"))
        count = result.scalar() or 0
    context.log.info("example_count=%s", count)
    return count
