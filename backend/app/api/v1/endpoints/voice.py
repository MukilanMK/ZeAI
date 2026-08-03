import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.ai.pipeline import process_turn
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.chat import ChatMessage, ChatSession
from app.models.user import User
from app.schemas.chat import AssistantReplyOut, ChatMessageOut, ChatSessionOut, TextQueryRequest

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/text", response_model=AssistantReplyOut)
async def ask_text(
    payload: TextQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        result = await process_turn(
            db, current_user, text=payload.text, session_id=payload.session_id,
            farm_id=payload.farm_id, language_hint=payload.language_hint,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))

    return AssistantReplyOut(
        session_id=result["session"].id,
        message=ChatMessageOut.model_validate(result["message"]),
        recommendation=result["recommendation"],
        pipeline_trace=result["pipeline_trace"],
    )


@router.post("/voice", response_model=AssistantReplyOut)
async def ask_voice(
    audio: UploadFile = File(...),
    session_id: str | None = Form(None),
    farm_id: str | None = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Empty audio upload")

    try:
        result = await process_turn(
            db, current_user, audio_bytes=audio_bytes, audio_filename=audio.filename or "audio.webm",
            session_id=session_id, farm_id=farm_id,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))

    return AssistantReplyOut(
        session_id=result["session"].id,
        message=ChatMessageOut.model_validate(result["message"]),
        recommendation=result["recommendation"],
        pipeline_trace=result["pipeline_trace"],
    )


@router.get("/sessions", response_model=list[ChatSessionOut])
def list_sessions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageOut])
def get_session_messages(
    session_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    session = db.get(ChatSession, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Session not found")
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
