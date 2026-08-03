from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.pipeline import process_turn
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.recommendation import Recommendation
from app.models.user import User
from app.schemas.recommendation import RecommendationOut, RecommendationRequest

router = APIRouter()

CATEGORY_QUERY_TEMPLATES = {
    "crop": "What crop should I grow{crop_clause}?",
    "fertilizer": "What fertilizer dose should I apply{crop_clause}?",
    "disease": "My {crop} crop has {symptom}, what should I do?",
    "irrigation": "What irrigation method should I use{crop_clause}?",
    "livestock": "Give me livestock guidance{crop_clause}.",
    "sustainability": "How can I make my farming more sustainable?",
}


def _build_query_text(payload: RecommendationRequest) -> str:
    if payload.query_text:
        return payload.query_text
    crop_clause = f" for {payload.crop}" if payload.crop else ""
    if payload.category == "disease":
        return CATEGORY_QUERY_TEMPLATES["disease"].format(
            crop=payload.crop or "my crop", symptom=payload.disease_symptom or "an unidentified issue"
        )
    template = CATEGORY_QUERY_TEMPLATES.get(payload.category, "Give me advice{crop_clause}.")
    return template.format(crop_clause=crop_clause)


@router.post("", response_model=RecommendationOut, status_code=status.HTTP_201_CREATED)
async def request_recommendation(
    payload: RecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query_text = _build_query_text(payload)
    result = await process_turn(db, current_user, text=query_text, farm_id=payload.farm_id)
    return result["recommendation"]


@router.get("", response_model=list[RecommendationOut])
def list_recommendations(
    category: str | None = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Recommendation).filter(Recommendation.user_id == current_user.id)
    if category:
        query = query.filter(Recommendation.category == category)
    return query.order_by(Recommendation.created_at.desc()).limit(limit).all()


@router.get("/{recommendation_id}", response_model=RecommendationOut)
def get_recommendation(
    recommendation_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    rec = db.get(Recommendation, recommendation_id)
    if not rec or rec.user_id != current_user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recommendation not found")
    return rec
