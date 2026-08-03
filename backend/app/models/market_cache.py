from datetime import datetime

from sqlalchemy import DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import IDMixin


class MarketPrice(IDMixin, Base):
    """Cached/seeded mandi (market) price entries, keyed by commodity + market."""

    __tablename__ = "market_prices"

    commodity: Mapped[str] = mapped_column(String(80), index=True)
    variety: Mapped[str | None] = mapped_column(String(80), nullable=True)
    market_name: Mapped[str] = mapped_column(String(120))
    state: Mapped[str] = mapped_column(String(80))
    district: Mapped[str | None] = mapped_column(String(80), nullable=True)

    min_price: Mapped[float] = mapped_column(Float)
    max_price: Mapped[float] = mapped_column(Float)
    modal_price: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(20), default="quintal")

    price_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source: Mapped[str] = mapped_column(String(30), default="seeded")  # data.gov.in|seeded
