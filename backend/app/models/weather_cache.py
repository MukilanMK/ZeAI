from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import IDMixin


class WeatherCache(IDMixin, Base):
    """Cache of weather lookups keyed by location, so the Context Engine and
    forecast UI don't hit the upstream provider on every request."""

    __tablename__ = "weather_cache"

    location_key: Mapped[str] = mapped_column(String(120), unique=True, index=True)  # "lat,lon" or "district,state"
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    current: Mapped[dict] = mapped_column(JSON)  # temp, humidity, rainfall, wind, condition
    forecast: Mapped[list] = mapped_column(JSON)  # 7-day forecast list
    alerts: Mapped[list | None] = mapped_column(JSON, nullable=True)

    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source: Mapped[str] = mapped_column(String(30), default="seeded")  # openweather|seeded
