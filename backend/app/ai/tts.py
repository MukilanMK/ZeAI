"""Text-to-Speech via edge-tts (Microsoft Edge's free neural TTS service — no API key,
good coverage of Indian languages). Synthesized audio is written to a static media
directory and served back as a URL the frontend <audio> element can play directly."""
import logging
import uuid
from pathlib import Path

import edge_tts

logger = logging.getLogger(__name__)

MEDIA_DIR = Path(__file__).resolve().parents[2] / "data" / "audio"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# Language code -> Edge neural voice. Verify/extend via `edge-tts --list-voices`.
VOICE_MAP: dict[str, str] = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural",
    "te": "te-IN-ShrutiNeural",
    "kn": "kn-IN-SapnaNeural",
    "ml": "ml-IN-SobhanaNeural",
    "mr": "mr-IN-AarohiNeural",
    "bn": "bn-IN-TanishaaNeural",
    "gu": "gu-IN-DhwaniNeural",
    "pa": "pa-IN-VaaniNeural",
}

DEFAULT_VOICE = VOICE_MAP["en"]


def resolve_voice(language_code: str | None) -> str:
    if not language_code:
        return DEFAULT_VOICE
    return VOICE_MAP.get(language_code.lower().split("-")[0], DEFAULT_VOICE)


async def synthesize_speech(text: str, language_code: str | None = "en") -> str | None:
    """Returns a web-servable relative path (e.g. /media/audio/xyz.mp3) or None on failure."""
    if not text.strip():
        return None
    voice = resolve_voice(language_code)
    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = MEDIA_DIR / filename
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(filepath))
        return f"/media/audio/{filename}"
    except Exception:
        logger.exception("TTS synthesis failed for voice=%s", voice)
        return None
