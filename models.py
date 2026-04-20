from sqlalchemy import (
    Table, Column, Integer, String, Text, Float,
    DateTime, ForeignKey, MetaData
)
from datetime import datetime

metadata = MetaData()

users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),

    Column("username", String(80), unique=True, nullable=False),
    Column("email", String(120), unique=True, nullable=False),
    Column("password_hash", String(255), nullable=False),

    Column("created_at", DateTime, default=datetime.utcnow),
    Column("last_login", DateTime, nullable=True),
)

analysis_history = Table(
    "analysis_history",
    metadata,
    Column("id", Integer, primary_key=True),

    Column("user_id", Integer, ForeignKey("users.id"), nullable=False),

    Column("input_text", Text, nullable=False),
    Column("sentiment_label", String(20)),
    Column("confidence_score", Float),

    Column("analysis_timestamp", DateTime, default=datetime.utcnow),
)