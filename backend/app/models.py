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

# Users table (auth skeleton)
users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("username", String, nullable=False, unique=True),
    Column("hashed_password", String, nullable=False),
    Column("email", String, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
)

# Plans, swaps, decisions for auditability
plans = Table(
    "plans",
    metadata,
    Column("id", String, primary_key=True),
    Column("date", DateTime(timezone=True), nullable=False),
    Column("metadata", JSON, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
)

swaps = Table(
    "swaps",
    metadata,
    Column("id", String, primary_key=True),
    Column("plan_id", String),
    Column("slot_id", String),
    Column("from_task_id", Integer),
    Column("to_task_id", Integer),
    Column("status", String, nullable=False, default='proposed'),
    Column("reason", String),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
    Column("updated_at", DateTime(timezone=True), server_default=func.now()),
)

decisions = Table(
    "decisions",
    metadata,
    Column("id", String, primary_key=True),
    Column("swap_id", String),
    Column("event_type", String, nullable=False),
    Column("payload", JSON, nullable=True),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
)

user_preferences = Table(
    "user_preferences",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer),
    Column("webhooks", JSON, nullable=True),
    Column("discord_webhook", String, nullable=True),
    Column("updated_at", DateTime(timezone=True), server_default=func.now()),
)
