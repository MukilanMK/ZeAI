"""Speech-to-Text via Groq's hosted Whisper (whisper-large-v3-turbo) — multilingual,
covers Hindi, Tamil, Telugu, Kannada, Marathi, Bengali, Punjabi, and 90+ other
languages out of the box. Falls back to a clear error the API layer can surface if
no audio backend is configured."""
import io
import logging

from app.ai.llm.client import get_groq_client
from app.core.config import settings

logger = logging.getLogger(__name__)


class TranscriptionResult:
    def __init__(self, text: str, language: str | None):
        self.text = text
        self.language = language


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> TranscriptionResult:
    """Send raw audio bytes to Groq Whisper and return transcript + detected language."""
    client = get_groq_client()
    try:
        response = client.audio.transcriptions.create(
            file=(filename, io.BytesIO(audio_bytes)),
            model=settings.GROQ_STT_MODEL,
            response_format="verbose_json",
        )
        text = getattr(response, "text", "") or ""
        language = getattr(response, "language", None)
        return TranscriptionResult(text=text.strip(), language=language)
    except Exception:
        logger.exception("STT transcription failed")
        return TranscriptionResult(text="", language=None)
