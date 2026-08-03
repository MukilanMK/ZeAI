from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class Farm(IDMixin, TimestampMixin, Base):
    __tablename__ = "farms"

    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(120))

    area_acres: Mapped[float] = mapped_column(Float, default=0.0)
    soil_type: Mapped[str | None] = mapped_column(String(60), nullable=True)  # e.g. black, red, alluvial, loamy
    water_source: Mapped[str | None] = mapped_column(String(60), nullable=True)  # borewell, canal, rainfed, drip

    state: Mapped[str | None] = mapped_column(String(80), nullable=True)
    district: Mapped[str | None] = mapped_column(String(80), nullable=True)
    village: Mapped[str | None] = mapped_column(String(120), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    farming_practice: Mapped[str] = mapped_column(String(30), default="conventional")  # conventional|organic|integrated

    owner: Mapped["User"] = relationship(back_populates="farms")
    crop_records: Mapped[list["CropRecord"]] = relationship(back_populates="farm", cascade="all, delete-orphan")
