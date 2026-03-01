from __future__ import annotations

from core.config import settings
from dagster import Definitions

from pipeline.assets import example_count
from pipeline.resources.db import DatabaseResource

defs = Definitions(
    assets=[example_count],
    resources={"db": DatabaseResource(database_url=settings.database_url)},
)
