from pydantic import BaseModel, ConfigDict


class KnowledgeDocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    source_org: str
    category: str
    language: str
    summary: str | None
    chunk_count: int


class KnowledgeSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    category: str | None = None


class KnowledgeSearchHit(BaseModel):
    document_id: str | None
    title: str
    source_org: str
    chunk_text: str
    score: float
