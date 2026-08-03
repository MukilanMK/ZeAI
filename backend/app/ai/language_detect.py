"""Language detection for text input. For voice input, Whisper's own detected
language (see app.ai.stt) is preferred since it hears the audio directly; this
module is the fallback for typed queries and for sanity-checking STT output."""
import logging

from langdetect import DetectorFactory, LangDetectException, detect

from app.core.config import settings

logger = logging.getLogger(__name__)

# Make detection deterministic across runs
DetectorFactory.seed = 42

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
}

DEFAULT_LANGUAGE = "en"


def detect_language(text: str) -> str:
    if not text or not text.strip():
        return DEFAULT_LANGUAGE
    try:
        code = detect(text)
    except LangDetectException:
        logger.debug("langdetect failed for text=%r, defaulting to %s", text[:40], DEFAULT_LANGUAGE)
        return DEFAULT_LANGUAGE
    return code if code in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
