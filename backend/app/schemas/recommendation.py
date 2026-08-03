from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RecommendationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    farm_id: str | None
    category: str
    title: str
    summary: str
    reasoning_trace: dict
    practice_type: str
    sustainability_score: float
    sustainability_breakdown: dict | None
    confidence: float
    citations: list | None
    created_at: datetime


class RecommendationRequest(BaseModel):
    """Direct (non-voice) request into the decision engine — used by the
    Crop Advisory page's structured form."""

    farm_id: str | None = None
    category: str = "crop"  # crop|fertilizer|irrigation|disease|sustainability|livestock
    crop: str | None = None
    disease_symptom: str | None = None
    query_text: str | None = None
