from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import IDMixin, TimestampMixin


class KnowledgeDocument(IDMixin, TimestampMixin, Base):
    """Metadata row for each source document ingested into the RAG vector store.
    The actual chunks/embeddings live in ChromaDB (see app.ai.rag) — this table is
    the human-facing catalogue used by the Knowledge Hub UI and for citations."""

    __tablename__ = "knowledge_documents"

    title: Mapped[str] = mapped_column(String(250))
    source_org: Mapped[str] = mapped_column(String(80))  # ICAR|TNAU|KVK|Government|Research
    category: Mapped[str] = mapped_column(String(40))  # crop|soil|pest|scheme|livestock|sustainability
    file_path: Mapped[str] = mapped_column(String(400))
    language: Mapped[str] = mapped_column(String(10), default="en")
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
