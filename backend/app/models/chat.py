from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class ChatSession(IDMixin, TimestampMixin, Base):
    __tablename__ = "chat_sessions"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(150), default="New conversation")

    user: Mapped["User"] = relationship(back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class ChatMessage(IDMixin, TimestampMixin, Base):
    """One turn of the voice/text pipeline, storing every intermediate artifact
    for explainability and audit — this is what powers the "why" behind a recommendation."""

    __tablename__ = "chat_messages"

    session_id: Mapped[str] = mapped_column(ForeignKey("chat_sessions.id"))

    role: Mapped[str] = mapped_column(String(10))  # user | assistant
    input_mode: Mapped[str] = mapped_column(String(10), default="text")  # voice | text

    raw_text: Mapped[str] = mapped_column(Text)
    detected_language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    intent: Mapped[str | None] = mapped_column(String(40), nullable=True)
    entities: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    retrieved_doc_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)
    recommendation_id: Mapped[str | None] = mapped_column(ForeignKey("recommendations.id"), nullable=True)

    response_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_url: Mapped[str | None] = mapped_column(String(300), nullable=True)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")
