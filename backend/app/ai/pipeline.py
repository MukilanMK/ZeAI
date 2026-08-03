"""The orchestrator: wires every AI component into the pipeline described in the
spec —

  Voice/Text -> STT -> Language Detection -> Intent Classification -> NER
    -> Context Builder -> RAG Retrieval -> Recommendation Engine
    -> Sustainability Engine -> LLM Explanation -> TTS -> Farmer Response

Every intermediate artifact is captured in `pipeline_trace` and persisted on the
ChatMessage/Recommendation rows, which is what lets the frontend show a "why this
recommendation" explanation instead of a black-box chat reply.
"""
import logging

from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from app.ai.context_engine import build_context
from app.ai.intent_classifier import classify_intent
from app.ai.language_detect import detect_language
from app.ai.llm.client import chat_complete
from app.ai.llm.prompts import FALLBACK_NO_LLM_TEMPLATE, RESPONSE_SYSTEM_PROMPT, RESPONSE_USER_TEMPLATE
from app.ai.ner import extract_entities
from app.ai.rag.retriever import format_for_prompt, retrieve
from app.ai.recommendation_engine import generate_recommendation
from app.ai.stt import transcribe_audio
from app.ai.sustainability_engine import score_recommendation
from app.ai.tts import synthesize_speech
from app.models.chat import ChatMessage, ChatSession
from app.models.recommendation import Recommendation
from app.models.user import User

logger = logging.getLogger(__name__)

RAG_CATEGORY_MAP = {
    "crop": "crop", "fertilizer": "soil", "disease": "disease",
    "sustainability": "sustainability", "government_scheme": "scheme", "livestock": "livestock",
}


def _get_or_create_session(db: Session, user: User, session_id: str | None) -> ChatSession:
    if session_id:
        session = db.get(ChatSession, session_id)
        if session and session.user_id == user.id:
            return session
    session = ChatSession(user_id=user.id, title="New conversation")
    db.add(session)
    db.flush()
    return session


async def process_turn(
    db: Session,
    user: User,
    *,
    text: str | None = None,
    audio_bytes: bytes | None = None,
    audio_filename: str = "audio.webm",
    session_id: str | None = None,
    farm_id: str | None = None,
    language_hint: str | None = None,
) -> dict:
    trace: dict = {"steps": []}

    input_mode = "voice" if audio_bytes else "text"
    detected_language = language_hint

    if audio_bytes:
        stt_result = await run_in_threadpool(transcribe_audio, audio_bytes, audio_filename)
        text = stt_result.text
        detected_language = detected_language or stt_result.language
        trace["steps"].append({"stage": "stt", "output": text, "language": stt_result.language})

    text = (text or "").strip()
    if not text:
        raise ValueError("No speech/text could be resolved from the input")

    if not detected_language:
        detected_language = detect_language(text)
    trace["steps"].append({"stage": "language_detection", "output": detected_language})

    intent, intent_confidence = classify_intent(text)
    trace["steps"].append({"stage": "intent_classification", "output": intent, "confidence": intent_confidence})

    entities = extract_entities(text)
    trace["steps"].append({"stage": "entity_recognition", "output": entities})

    context = build_context(db, user, farm_id, entities)
    trace["steps"].append({"stage": "context_builder", "output": context.as_dict()})

    rag_category = RAG_CATEGORY_MAP.get(intent)
    retrieved_chunks = retrieve(text, category=rag_category)
    trace["steps"].append({
        "stage": "rag_retrieval",
        "output": [{"title": c.title, "source": c.source_org, "score": c.score} for c in retrieved_chunks],
    })

    draft = generate_recommendation(intent, entities, context)
    trace["steps"].append({"stage": "recommendation_engine", "output": {"title": draft.title, "confidence": draft.confidence}})

    sustainability = score_recommendation(draft, context)
    trace["steps"].append({"stage": "sustainability_engine", "output": {"practice_type": sustainability.practice_type, "score": sustainability.score}})

    recommendation = Recommendation(
        user_id=user.id,
        farm_id=context.farm.id if context.farm else None,
        category=draft.category,
        title=draft.title,
        summary=draft.summary,
        reasoning_trace=draft.reasoning_trace,
        practice_type=sustainability.practice_type,
        sustainability_score=sustainability.score,
        sustainability_breakdown=sustainability.breakdown,
        confidence=draft.confidence,
        citations=[{"title": c.title, "source_org": c.source_org, "score": c.score} for c in retrieved_chunks],
    )
    db.add(recommendation)
    db.flush()

    response_text = await run_in_threadpool(
        chat_complete,
        RESPONSE_SYSTEM_PROMPT.format(language=detected_language),
        RESPONSE_USER_TEMPLATE.format(
            query=text,
            intent=intent,
            entities=entities,
            title=draft.title,
            summary=draft.summary,
            practice_type=sustainability.practice_type,
            sustainability_score=sustainability.score,
            reasoning=draft.reasoning_trace,
            knowledge_excerpts=format_for_prompt(retrieved_chunks),
            language=detected_language,
        ),
    )
    if not response_text:
        response_text = FALLBACK_NO_LLM_TEMPLATE.format(
            title=draft.title, summary=draft.summary,
            practice_type=sustainability.practice_type, sustainability_score=sustainability.score,
        )
    trace["steps"].append({"stage": "llm_explanation", "output": response_text})

    audio_url = await synthesize_speech(response_text, detected_language)
    trace["steps"].append({"stage": "tts", "output": audio_url})

    session = _get_or_create_session(db, user, session_id)
    if session.title == "New conversation":
        session.title = text[:60]

    user_message = ChatMessage(
        session_id=session.id, role="user", input_mode=input_mode, raw_text=text,
        detected_language=detected_language, intent=intent, entities=entities,
    )
    assistant_message = ChatMessage(
        session_id=session.id, role="assistant", input_mode=input_mode, raw_text=response_text,
        detected_language=detected_language, intent=intent,
        retrieved_doc_ids=[c.document_id for c in retrieved_chunks if c.document_id],
        recommendation_id=recommendation.id, response_text=response_text, audio_url=audio_url,
    )
    db.add_all([user_message, assistant_message])
    db.commit()
    db.refresh(assistant_message)
    db.refresh(recommendation)

    return {
        "session": session,
        "message": assistant_message,
        "recommendation": recommendation,
        "pipeline_trace": trace,
    }
