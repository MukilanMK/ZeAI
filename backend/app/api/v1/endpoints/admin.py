from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.rag.ingest import ingest_all
from app.core.deps import require_admin
from app.db.session import get_db
from app.models.chat import ChatMessage
from app.models.farm import Farm
from app.models.livestock import Livestock
from app.models.recommendation import Recommendation
from app.models.scheme import GovernmentScheme
from app.models.user import User
from app.schemas.scheme import SchemeCreate, SchemeOut
from app.schemas.user import UserOut

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/stats")
def platform_stats(db: Session = Depends(get_db)):
    total_recommendations = db.query(Recommendation).count()
    scores = [r[0] for r in db.query(Recommendation.sustainability_score).all()]
    avg_score = round(sum(scores) / len(scores), 1) if scores else None

    return {
        "total_users": db.query(User).count(),
        "total_farms": db.query(Farm).count(),
        "total_livestock_entries": db.query(Livestock).count(),
        "total_recommendations": total_recommendations,
        "total_chat_messages": db.query(ChatMessage).count(),
        "recommendations_by_category": {
            category: db.query(Recommendation).filter(Recommendation.category == category).count()
            for category, in db.query(Recommendation.category).distinct().all()
        },
        "average_sustainability_score": avg_score,
    }


@router.get("/users", response_model=list[UserOut])
def list_users(limit: int = 100, db: Session = Depends(get_db)):
    return db.query(User).order_by(User.created_at.desc()).limit(limit).all()


@router.patch("/users/{user_id}/toggle-active", response_model=UserOut)
def toggle_user_active(user_id: str, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user


@router.post("/schemes", response_model=SchemeOut, status_code=status.HTTP_201_CREATED)
def create_scheme(payload: SchemeCreate, db: Session = Depends(get_db)):
    scheme = GovernmentScheme(**payload.model_dump())
    db.add(scheme)
    db.commit()
    db.refresh(scheme)
    return scheme


@router.post("/knowledge/reingest")
def reingest_knowledge(db: Session = Depends(get_db)):
    """Re-runs the RAG ingestion pipeline over app/data/knowledge_sources — use after
    adding/updating documents there without restarting the server."""
    return ingest_all(db)
