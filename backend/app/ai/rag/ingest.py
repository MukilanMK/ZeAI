"""Knowledge ingestion: reads app/data/knowledge_sources/manifest.json + the text
files it points to, chunks each document, embeds the chunks, and upserts them into
ChromaDB. Also syncs a KnowledgeDocument catalogue row per source into the SQL DB
for the Knowledge Hub UI and for citations. Run via scripts/ingest_knowledge.py.

In production, `manifest.json` entries would point at real ICAR/TNAU/KVK PDFs run
through a PDF-to-text step first; for this build the sources are curated markdown
excerpts covering the same content areas (clearly labeled as sample knowledge)."""
import json
import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.ai.rag.chunking import chunk_text
from app.ai.rag.embeddings import embed_texts
from app.ai.rag.vector_store import upsert_chunks
from app.core.config import settings
from app.models.knowledge import KnowledgeDocument

logger = logging.getLogger(__name__)

SOURCE_DIR = Path(settings.KNOWLEDGE_SOURCE_DIR)
MANIFEST_PATH = SOURCE_DIR / "manifest.json"


def load_manifest() -> list[dict]:
    if not MANIFEST_PATH.exists():
        logger.warning("No manifest.json found at %s", MANIFEST_PATH)
        return []
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def ingest_all(db: Session) -> dict:
    manifest = load_manifest()
    total_chunks = 0
    documents_processed = 0

    for entry in manifest:
        file_path = SOURCE_DIR / entry["file"]
        if not file_path.exists():
            logger.warning("Manifest references missing file: %s", file_path)
            continue

        text = file_path.read_text(encoding="utf-8")
        chunks = chunk_text(text)
        if not chunks:
            continue

        existing = db.query(KnowledgeDocument).filter_by(title=entry["title"]).first()
        doc = existing or KnowledgeDocument(
            title=entry["title"],
            source_org=entry["source_org"],
            category=entry["category"],
            file_path=str(file_path),
            language=entry.get("language", "en"),
            summary=entry.get("summary"),
        )
        doc.chunk_count = len(chunks)
        if not existing:
            db.add(doc)
        db.flush()  # ensure doc.id is populated

        embeddings = embed_texts(chunks)
        ids = [f"{doc.id}-{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "document_id": doc.id,
                "title": doc.title,
                "source_org": doc.source_org,
                "category": doc.category,
            }
            for _ in chunks
        ]
        upsert_chunks(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)

        total_chunks += len(chunks)
        documents_processed += 1
        logger.info("Ingested %s (%d chunks)", doc.title, len(chunks))

    db.commit()
    return {"documents_processed": documents_processed, "total_chunks": total_chunks}
