from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.recommendation import RecommendationOut


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    role: str
    input_mode: str
    raw_text: str
    detected_language: str | None
    intent: str | None
    entities: dict | None
    response_text: str | None
    audio_url: str | None
    created_at: datetime


class ChatSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    created_at: datetime


class TextQueryRequest(BaseModel):
    session_id: str | None = None
    text: str
    language_hint: str | None = None
    farm_id: str | None = None


class AssistantReplyOut(BaseModel):
    session_id: str
    message: ChatMessageOut
    recommendation: RecommendationOut | None = None
    pipeline_trace: dict
