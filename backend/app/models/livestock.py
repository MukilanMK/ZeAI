from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class Livestock(IDMixin, TimestampMixin, Base):
    __tablename__ = "livestock"

    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))

    animal_type: Mapped[str] = mapped_column(String(30))  # cattle|goat|poultry|bee_colony
    breed: Mapped[str | None] = mapped_column(String(80), nullable=True)
    count: Mapped[int] = mapped_column(Integer, default=1)
    age_months: Mapped[int | None] = mapped_column(Integer, nullable=True)

    avg_yield_per_day: Mapped[float | None] = mapped_column(Float, nullable=True)  # litres for dairy, eggs/day etc
    health_status: Mapped[str] = mapped_column(String(30), default="healthy")

    owner: Mapped["User"] = relationship(back_populates="livestock")
