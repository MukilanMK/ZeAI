"""Chunks + embeds every document in app/data/knowledge_sources (per manifest.json)
into the ChromaDB vector store, and syncs KnowledgeDocument catalogue rows.

Run: python scripts/ingest_knowledge.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ai.rag.ingest import ingest_all  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402


def main():
    db = SessionLocal()
    try:
        result = ingest_all(db)
        print(f"Ingested {result['documents_processed']} documents, {result['total_chunks']} chunks total.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
