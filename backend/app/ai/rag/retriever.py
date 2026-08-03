"""Retriever: embeds a query and pulls the most relevant grounded knowledge chunks
out of ChromaDB, formatted for both the LLM prompt and the API's citation payload."""
from dataclasses import dataclass

from app.ai.rag.embeddings import embed_query
from app.ai.rag.vector_store import collection_count, query_chunks
from app.core.config import settings


@dataclass
class RetrievedChunk:
    document_id: str | None
    title: str
    source_org: str
    text: str
    score: float


def retrieve(query: str, top_k: int | None = None, category: str | None = None) -> list[RetrievedChunk]:
    if collection_count() == 0:
        return []

    top_k = top_k or settings.RAG_TOP_K
    where = {"category": category} if category else None
    query_embedding = embed_query(query)
    results = query_chunks(query_embedding, top_k=top_k, where=where)

    chunks: list[RetrievedChunk] = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for i in range(len(ids)):
        meta = metadatas[i] or {}
        # cosine distance -> similarity score in [0, 1]
        score = max(0.0, 1.0 - distances[i]) if i < len(distances) else 0.0
        chunks.append(
            RetrievedChunk(
                document_id=meta.get("document_id"),
                title=meta.get("title", "Untitled"),
                source_org=meta.get("source_org", "Unknown"),
                text=documents[i],
                score=round(score, 3),
            )
        )
    return chunks


def format_for_prompt(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "No specific reference material found — answer conservatively."
    lines = []
    for c in chunks:
        lines.append(f"[{c.source_org} — {c.title}] {c.text}")
    return "\n\n".join(lines)
