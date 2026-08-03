from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.rag.retriever import retrieve
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.knowledge import KnowledgeDocument
from app.models.user import User
from app.schemas.knowledge import KnowledgeDocumentOut, KnowledgeSearchHit, KnowledgeSearchRequest

router = APIRouter()


@router.get("/documents", response_model=list[KnowledgeDocumentOut])
def list_documents(
    category: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(KnowledgeDocument)
    if category:
        query = query.filter(KnowledgeDocument.category == category)
    return query.order_by(KnowledgeDocument.title.asc()).all()


@router.post("/search", response_model=list[KnowledgeSearchHit])
def search_knowledge(payload: KnowledgeSearchRequest, current_user: User = Depends(get_current_user)):
    chunks = retrieve(payload.query, top_k=payload.top_k, category=payload.category)
    return [
        KnowledgeSearchHit(
            document_id=c.document_id, title=c.title, source_org=c.source_org, chunk_text=c.text, score=c.score
        )
        for c in chunks
    ]
