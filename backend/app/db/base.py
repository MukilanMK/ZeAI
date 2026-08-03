"""Declarative base + a single import point that registers every model with
SQLAlchemy's metadata, so `Base.metadata.create_all` picks up all tables."""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import models so they're registered on Base.metadata (used by create_all / Alembic)
from app.models import (  # noqa: E402,F401
    user,
    farm,
    crop,
    livestock,
    chat,
    recommendation,
    notification,
    weather_cache,
    market_cache,
    scheme,
    knowledge,
)
