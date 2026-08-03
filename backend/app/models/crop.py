from datetime import date

from sqlalchemy import Date, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class CropRecord(IDMixin, TimestampMixin, Base):
    """A single crop-cycle entry in a farm's crop history."""

    __tablename__ = "crop_records"

    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id"))

    crop_name: Mapped[str] = mapped_column(String(80), index=True)
    variety: Mapped[str | None] = mapped_column(String(80), nullable=True)
    season: Mapped[str] = mapped_column(String(20))  # kharif | rabi | zaid
    sowing_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_harvest_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    area_acres: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active|harvested|failed
    yield_quantity_kg: Mapped[float | None] = mapped_column(Float, nullable=True)

    farm: Mapped["Farm"] = relationship(back_populates="crop_records")
