"""Persistent ChromaDB collection holding embedded knowledge chunks, with a pure NumPy fallback if ChromaDB is unavailable."""
import json
import logging
import threading
from pathlib import Path

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)

_client = None
_collection = None
_lock = threading.Lock()

COLLECTION_NAME = "agri_knowledge"

try:
    import chromadb
    HAS_CHROMADB = True
except Exception as e:
    logger.warning("ChromaDB not available (%s), using pure-NumPy vector store fallback.", e)
    HAS_CHROMADB = False


class NumPyVectorStore:
    """Lightweight persistent vector store for environments without ChromaDB C++ wheels."""

    def __init__(self, persist_dir: str):
        self.persist_dir = Path(persist_dir)
        self.persist_file = self.persist_dir / "vector_store.json"
        self.data = {"ids": [], "embeddings": [], "documents": [], "metadatas": []}
        self.load()

    def load(self):
        if self.persist_file.exists():
            try:
                self.data = json.loads(self.persist_file.read_text(encoding="utf-8"))
            except Exception as e:
                logger.error("Failed to load numpy vector store: %s", e)

    def save(self):
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.persist_file.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")

    def upsert(self, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict]):
        id_map = {id_: idx for idx, id_ in enumerate(self.data["ids"])}
        for id_, emb, doc, meta in zip(ids, embeddings, documents, metadatas):
            if id_ in id_map:
                idx = id_map[id_]
                self.data["embeddings"][idx] = emb
                self.data["documents"][idx] = doc
                self.data["metadatas"][idx] = meta
            else:
                self.data["ids"].append(id_)
                self.data["embeddings"].append(emb)
                self.data["documents"].append(doc)
                self.data["metadatas"].append(meta)
        self.save()

    def count(self) -> int:
        return len(self.data["ids"])

    def query(self, query_embeddings: list[list[float]], n_results: int, where: dict | None = None) -> dict:
        if not self.data["embeddings"]:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

        q_emb = np.array(query_embeddings[0], dtype=np.float32)
        all_embs = np.array(self.data["embeddings"], dtype=np.float32)

        q_norm = np.linalg.norm(q_emb)
        all_norms = np.linalg.norm(all_embs, axis=1)
        all_norms[all_norms == 0] = 1e-10
        if q_norm == 0:
            q_norm = 1e-10

        similarities = np.dot(all_embs, q_emb) / (all_norms * q_norm)
        distances = 1.0 - similarities

        valid_indices = []
        for idx, meta in enumerate(self.data["metadatas"]):
            if where:
                match = True
                for k, v in where.items():
                    if meta.get(k) != v:
                        match = False
                        break
                if match:
                    valid_indices.append(idx)
            else:
                valid_indices.append(idx)

        if not valid_indices:
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

        valid_distances = distances[valid_indices]
        sorted_order = np.argsort(valid_distances)[:n_results]

        res_ids = [self.data["ids"][valid_indices[i]] for i in sorted_order]
        res_docs = [self.data["documents"][valid_indices[i]] for i in sorted_order]
        res_metas = [self.data["metadatas"][valid_indices[i]] for i in sorted_order]
        res_dists = [float(valid_distances[i]) for i in sorted_order]

        return {
            "ids": [res_ids],
            "documents": [res_docs],
            "metadatas": [res_metas],
            "distances": [res_dists],
        }


def get_collection():
    global _client, _collection
    if _collection is None:
        with _lock:
            if _collection is None:
                if HAS_CHROMADB:
                    try:
                        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
                        _collection = _client.get_or_create_collection(
                            name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
                        )
                    except Exception as e:
                        logger.warning("ChromaDB initialization failed (%s), switching to NumPyVectorStore.", e)
                        _collection = NumPyVectorStore(persist_dir=settings.CHROMA_PERSIST_DIR)
                else:
                    _collection = NumPyVectorStore(persist_dir=settings.CHROMA_PERSIST_DIR)
    return _collection


def upsert_chunks(ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict]) -> None:
    if not ids:
        return
    collection = get_collection()
    collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)


def query_chunks(query_embedding: list[float], top_k: int, where: dict | None = None) -> dict:
    collection = get_collection()
    return collection.query(query_embeddings=[query_embedding], n_results=top_k, where=where)


def collection_count() -> int:
    try:
        return get_collection().count()
    except Exception:
        return 0

