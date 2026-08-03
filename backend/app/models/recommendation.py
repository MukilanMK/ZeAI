from sqlalchemy import JSON, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class Recommendation(IDMixin, TimestampMixin, Base):
    """Output of the Recommendation + Sustainability Decision Engine.

    The LLM never invents this content — it only explains it. Every field here is
    produced deterministically by app.ai.recommendation_engine / sustainability_engine
    so the recommendation stays auditable and explainable.
    """

    __tablename__ = "recommendations"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    farm_id: Mapped[str | None] = mapped_column(ForeignKey("farms.id"), nullable=True)

    category: Mapped[str] = mapped_column(String(30))  # crop|fertilizer|irrigation|disease|sustainability|livestock
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text)

    # Structured decision trail — {"rules_fired": [...], "inputs_used": {...}, "weights": {...}}
    reasoning_trace: Mapped[dict] = mapped_column(JSON)

    practice_type: Mapped[str] = mapped_column(String(20), default="integrated")  # organic|chemical|integrated
    sustainability_score: Mapped[float] = mapped_column(Float, default=0.0)  # 0-100
    sustainability_breakdown: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    confidence: Mapped[float] = mapped_column(Float, default=0.0)  # 0-1
    citations: Mapped[list | None] = mapped_column(JSON, nullable=True)  # knowledge doc citations

    user: Mapped["User"] = relationship(back_populates="recommendations")
