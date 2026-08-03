"""Intent classification: fast keyword scoring first, LLM structured fallback when
confidence is low (handles regional-language phrasing keyword lists won't catch).
Both paths are deterministic in *output shape* (intent, confidence) even though the
fallback path calls out to the LLM — only the final farmer-facing explanation is
free-form generation; intent is still a closed label set the pipeline switches on."""
import json
import logging

from app.ai.llm.client import chat_complete

logger = logging.getLogger(__name__)

INTENTS = [
    "weather", "crop", "disease", "government_scheme", "market", "fertilizer",
    "livestock", "sustainability", "irrigation", "general",
]

KEYWORDS: dict[str, list[str]] = {
    "weather": ["weather", "rain", "rainfall", "temperature", "forecast", "monsoon", "climate", "humidity", "storm"],
    "disease": ["disease", "pest", "infection", "insect", "fungus", "blight", "wilt", "rot", "yellowing", "spots", "attack", "worm"],
    "government_scheme": ["scheme", "subsidy", "loan", "insurance", "yojana", "government", "pm-kisan", "kisan credit", "compensation"],
    "market": ["price", "market", "mandi", "sell", "rate", "cost", "profit", "buyer", "demand"],
    "fertilizer": ["fertilizer", "fertiliser", "urea", "dap", "npk", "nutrient", "manure", "compost", "dose", "nitrogen"],
    "livestock": ["cow", "buffalo", "cattle", "goat", "poultry", "chicken", "milk", "livestock", "animal", "bee", "fodder"],
    "sustainability": ["organic", "sustainable", "eco-friendly", "natural farming", "chemical-free", "carbon", "soil health"],
    "irrigation": ["irrigation", "water", "drip", "sprinkler", "borewell", "canal", "watering"],
    "crop": ["crop", "sow", "sowing", "plant", "harvest", "yield", "seed", "variety", "grow", "cultivation", "season"],
}


def _keyword_classify(text: str) -> tuple[str, float]:
    text_lower = text.lower()
    scores: dict[str, int] = {intent: 0 for intent in KEYWORDS}
    for intent, words in KEYWORDS.items():
        for w in words:
            if w in text_lower:
                scores[intent] += 1

    best_intent = max(scores, key=lambda k: scores[k])
    best_score = scores[best_intent]
    if best_score == 0:
        return "general", 0.0

    total_hits = sum(scores.values())
    confidence = min(1.0, best_score / max(total_hits, 1) + 0.15 * best_score)
    return best_intent, round(confidence, 2)


def _llm_classify(text: str) -> tuple[str, float]:
    system = (
        "Classify the farmer's message into exactly one intent from this list: "
        f"{', '.join(INTENTS)}. Respond with strict JSON only: "
        '{"intent": "<one of the list>", "confidence": <0-1 float>}'
    )
    raw = chat_complete(system_prompt=system, user_prompt=text, temperature=0.0, max_tokens=60)
    try:
        parsed = json.loads(raw)
        intent = parsed.get("intent", "general")
        confidence = float(parsed.get("confidence", 0.5))
        if intent not in INTENTS:
            intent = "general"
        return intent, confidence
    except (json.JSONDecodeError, TypeError, ValueError):
        logger.warning("LLM intent classification returned non-JSON output: %r", raw[:120])
        return "general", 0.3


def classify_intent(text: str, confidence_threshold: float = 0.35) -> tuple[str, float]:
    intent, confidence = _keyword_classify(text)
    if confidence >= confidence_threshold:
        return intent, confidence
    # Low-confidence keyword match (often non-English text) -> ask the LLM
    return _llm_classify(text)
