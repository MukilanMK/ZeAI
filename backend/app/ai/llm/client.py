"""Thin LLM client wrapper.

Groq is the default provider (free-tier, OpenAI-compatible, hosts Llama 3 / Qwen /
Whisper under one API key — see docs/ARCHITECTURE.md#ai-components). The client is
kept behind this one function so swapping providers later (Ollama, OpenAI, etc.) only
touches this file, not every call site.

IMPORTANT: this client is used ONLY to (a) transcribe/synthesize speech and
(b) turn a decision the Recommendation Engine already made into fluent, multilingual
prose. It is never asked to invent the recommendation itself — see
app/ai/recommendation_engine.py and app/ai/pipeline.py.
"""
import logging

from groq import Groq

from app.core.config import settings

logger = logging.getLogger(__name__)

_client: Groq | None = None


def get_groq_client() -> Groq:
    global _client
    if _client is None:
        if not settings.GROQ_API_KEY:
            logger.warning("GROQ_API_KEY is not set — LLM/STT calls will fail until configured in .env")
        _client = Groq(api_key=settings.GROQ_API_KEY or "missing-key")
    return _client


def chat_complete(
    system_prompt: str,
    user_prompt: str,
    temperature: float | None = None,
    max_tokens: int = 700,
) -> str:
    """Single-turn chat completion. Returns plain text."""
    client = get_groq_client()
    try:
        completion = client.chat.completions.create(
            model=settings.GROQ_LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
            max_tokens=max_tokens,
        )
        return completion.choices[0].message.content or ""
    except Exception:
        logger.exception("LLM chat completion failed; falling back to templated response")
        return ""
