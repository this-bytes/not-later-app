from sqlalchemy import Table, Column, Integer, String, MetaData, DateTime, JSON, Enum
from sqlalchemy.sql import func

metadata = MetaData()

task = Table(
    "tasks",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("title", String, nullable=False),
    Column("description", String, nullable=True),
    Column("metadata", JSON, nullable=False),  # JSONB semantics in Postgres
    Column("state", String, nullable=False, default="backlog"),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
    Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now()),
)
