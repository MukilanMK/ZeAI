"""Domain entity extraction for farmer queries.

A trained NER model (e.g. a fine-tuned DistilBERT/spaCy pipeline) needs labeled
agricultural data this project doesn't have yet. Instead we use a gazetteer +
regex extractor: deterministic, instant, and works without training data or GPU —
a defensible MVP choice for a domain with a fairly closed vocabulary (crop names,
states, soil types don't change). Swap-in point: replace `extract_entities` internals
with a fine-tuned model call once labeled data exists; the return shape is the
contract the rest of the pipeline depends on, so callers won't need to change.
"""
import re

CROPS = [
    "rice", "paddy", "wheat", "maize", "corn", "sugarcane", "cotton", "groundnut",
    "sunflower", "soybean", "millet", "ragi", "jowar", "bajra", "pulses", "gram",
    "chickpea", "pigeon pea", "tur", "moong", "urad", "banana", "mango", "coconut",
    "tomato", "onion", "potato", "brinjal", "chilli", "chili", "turmeric", "ginger",
    "tea", "coffee", "tobacco", "jute", "mustard", "sesame", "arecanut", "cardamom",
    "grapes", "papaya", "guava", "pomegranate", "okra", "bhindi", "cabbage",
    "cauliflower", "carrot", "beans", "peas", "watermelon", "muskmelon",
]

DISEASES_PESTS = [
    "blast", "blight", "rust", "wilt", "rot", "mildew", "leaf spot", "leaf curl",
    "aphid", "aphids", "bollworm", "stem borer", "whitefly", "thrips", "mealybug",
    "nematode", "fungus", "fungal", "yellowing", "mosaic virus", "smut", "canker",
]

SOIL_TYPES = ["black soil", "red soil", "alluvial soil", "loamy soil", "sandy soil", "clay soil", "laterite soil"]

WATER_SOURCES = ["borewell", "canal", "rainfed", "drip irrigation", "sprinkler", "tank", "river", "well"]

LIVESTOCK = ["cow", "buffalo", "cattle", "goat", "sheep", "poultry", "chicken", "hen", "duck", "bee", "beekeeping", "fish", "pig"]

FERTILIZERS = ["urea", "dap", "npk", "potash", "compost", "vermicompost", "farmyard manure", "fym", "biofertilizer", "zinc sulphate", "gypsum"]

SEASONS = ["kharif", "rabi", "zaid", "summer", "monsoon", "winter"]

INDIAN_STATES = [
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa",
    "gujarat", "haryana", "himachal pradesh", "jharkhand", "karnataka", "kerala",
    "madhya pradesh", "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland",
    "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana", "tripura",
    "uttar pradesh", "uttarakhand", "west bengal", "puducherry", "jammu and kashmir",
]


def _find_any(text_lower: str, vocabulary: list[str]) -> list[str]:
    found = []
    for term in vocabulary:
        if re.search(rf"\b{re.escape(term)}\b", text_lower):
            found.append(term)
    return found


def extract_entities(text: str) -> dict:
    text_lower = text.lower()

    entities: dict = {
        "crop": _find_any(text_lower, CROPS),
        "disease_pest": _find_any(text_lower, DISEASES_PESTS),
        "soil": _find_any(text_lower, SOIL_TYPES),
        "water_source": _find_any(text_lower, WATER_SOURCES),
        "livestock": _find_any(text_lower, LIVESTOCK),
        "fertilizer": _find_any(text_lower, FERTILIZERS),
        "season": _find_any(text_lower, SEASONS),
        "location": _find_any(text_lower, INDIAN_STATES),
    }

    # Numeric quantities with units, e.g. "5 acres", "2 kg", "10 days"
    quantities = re.findall(r"(\d+(?:\.\d+)?)\s*(acre|acres|kg|kilogram|quintal|litre|liter|day|days|week|weeks)", text_lower)
    entities["quantities"] = [{"value": float(v), "unit": u} for v, u in quantities]

    return {k: v for k, v in entities.items() if v}
