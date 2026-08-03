from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class GovernmentScheme(IDMixin, TimestampMixin, Base):
    __tablename__ = "government_schemes"

    name: Mapped[str] = mapped_column(String(200), index=True)
    level: Mapped[str] = mapped_column(String(20), default="central")  # central|state
    state: Mapped[str | None] = mapped_column(String(80), nullable=True)  # null = all-India

    category: Mapped[str] = mapped_column(String(40))  # subsidy|insurance|credit|infrastructure|training
    description: Mapped[str] = mapped_column(Text)
    eligibility: Mapped[str] = mapped_column(Text)
    benefits: Mapped[str] = mapped_column(Text)
    application_process: Mapped[str] = mapped_column(Text)

    target_farmer_types: Mapped[list | None] = mapped_column(JSON, nullable=True)
    official_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
