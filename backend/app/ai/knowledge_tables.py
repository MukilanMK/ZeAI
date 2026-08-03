"""Structured decision tables — the "Rules + Agricultural Knowledge" half of the
Recommendation Engine (see app/ai/recommendation_engine.py). These are deliberately
plain Python data, not buried in prose, so the engine's decisions are inspectable
and testable. The RAG pipeline (app/ai/rag) supplies the unstructured, cited
explanation material; these tables supply the structured facts the engine reasons
over. Swap-in point for the "ML" leg of the spec: once labeled outcome data exists
(e.g. yield vs. dose vs. soil), replace FERTILIZER_DOSE_TABLE lookups with a trained
regressor behind the same `lookup_fertilizer_dose` function signature.
"""

# crop -> {soils it suits, water need class, seasons, base NPK dose kg/ha, notes}
CROP_PROFILES: dict[str, dict] = {
    "rice": {
        "suitable_soils": ["clay", "clay-loam", "alluvial"],
        "water_need": "high",
        "seasons": ["kharif"],
        "npk_kg_per_acre": {"n": 48, "p": 24, "k": 24},
        "duration_days": 120,
    },
    "wheat": {
        "suitable_soils": ["loamy", "alluvial", "black"],
        "water_need": "medium",
        "seasons": ["rabi"],
        "npk_kg_per_acre": {"n": 48, "p": 24, "k": 16},
        "duration_days": 130,
    },
    "cotton": {
        "suitable_soils": ["black", "alluvial"],
        "water_need": "medium",
        "seasons": ["kharif"],
        "npk_kg_per_acre": {"n": 32, "p": 16, "k": 16},
        "duration_days": 170,
    },
    "maize": {
        "suitable_soils": ["loamy", "red", "black", "alluvial"],
        "water_need": "medium",
        "seasons": ["kharif", "rabi"],
        "npk_kg_per_acre": {"n": 48, "p": 24, "k": 16},
        "duration_days": 100,
    },
    "groundnut": {
        "suitable_soils": ["red", "sandy", "loamy"],
        "water_need": "low",
        "seasons": ["kharif", "rabi"],
        "npk_kg_per_acre": {"n": 8, "p": 16, "k": 16},
        "duration_days": 110,
    },
    "sugarcane": {
        "suitable_soils": ["loamy", "clay-loam", "alluvial"],
        "water_need": "high",
        "seasons": ["kharif", "rabi"],
        "npk_kg_per_acre": {"n": 100, "p": 22, "k": 22},
        "duration_days": 330,
    },
    "tomato": {
        "suitable_soils": ["loamy", "red", "sandy"],
        "water_need": "medium",
        "seasons": ["rabi", "zaid"],
        "npk_kg_per_acre": {"n": 40, "p": 20, "k": 20},
        "duration_days": 90,
    },
}

DISEASE_MANAGEMENT: dict[str, dict] = {
    "blast": {
        "crops": ["rice"],
        "type": "fungal",
        "organic_action": "Avoid excess nitrogen; apply Pseudomonas fluorescens as seed treatment/foliar spray; ensure balanced potassium.",
        "chemical_action": "Apply a tricyclazole-based fungicide at first sign of lesions, following label dose and pre-harvest interval.",
        "severity": "high",
    },
    "blight": {
        "crops": ["wheat", "tomato", "potato"],
        "type": "fungal",
        "organic_action": "Remove and destroy infected plant debris; apply neem oil or Trichoderma-based biofungicide preventively.",
        "chemical_action": "Apply a copper-oxychloride or mancozeb-based fungicide at early symptom onset.",
        "severity": "high",
    },
    "wilt": {
        "crops": ["cotton", "tomato", "chickpea"],
        "type": "fungal/soil-borne",
        "organic_action": "Use Trichoderma-enriched FYM at sowing; practice crop rotation with a non-host crop for 2-3 seasons.",
        "chemical_action": "Soil-drench with a carbendazim-based fungicide around affected plants; avoid waterlogging.",
        "severity": "medium",
    },
    "aphid": {
        "crops": ["cotton", "wheat", "tomato"],
        "type": "sucking pest",
        "organic_action": "Spray neem oil (5 ml/litre) or introduce ladybird beetles; avoid excess nitrogen which favors aphid buildup.",
        "chemical_action": "Apply an imidacloprid-based systemic insecticide if population crosses threshold (aphids visibly covering shoot tips).",
        "severity": "low",
    },
    "bollworm": {
        "crops": ["cotton"],
        "type": "boring pest",
        "organic_action": "Install pheromone traps (5/ha) for monitoring; conserve natural predators; use Bt-based biopesticide sprays.",
        "chemical_action": "Rotate insecticide mode-of-action groups; spray only after crossing 8-10 moths/trap/night threshold.",
        "severity": "high",
    },
    "leaf curl": {
        "crops": ["cotton", "tomato", "chilli"],
        "type": "viral (whitefly-transmitted)",
        "organic_action": "Control whitefly vector with yellow sticky traps and neem oil; remove and destroy infected plants early.",
        "chemical_action": "Apply a whitefly-targeted systemic insecticide to break the transmission cycle; no direct cure for the virus itself.",
        "severity": "medium",
    },
}

IRRIGATION_SUITABILITY: dict[str, dict] = {
    "drip": {"best_for_water_need": ["low", "medium"], "best_crops": ["cotton", "tomato", "sugarcane", "groundnut"], "water_saving_pct": 40},
    "sprinkler": {"best_for_water_need": ["low", "medium"], "best_crops": ["wheat", "groundnut", "maize"], "water_saving_pct": 25},
    "awd_flood": {"best_for_water_need": ["high"], "best_crops": ["rice"], "water_saving_pct": 20},
}

LIVESTOCK_GUIDANCE: dict[str, dict] = {
    "cattle": {
        "feed_ratio": "1:1:0.5 dry fodder : green fodder : concentrate",
        "vaccination": ["FMD (biannual)", "HS (annual, pre-monsoon)"],
        "deworm_frequency_months": 4,
    },
    "buffalo": {
        "feed_ratio": "1:1:0.5 dry fodder : green fodder : concentrate",
        "vaccination": ["FMD (biannual)", "HS (annual, pre-monsoon)"],
        "deworm_frequency_months": 4,
    },
    "goat": {
        "feed_ratio": "browse/tree fodder primary, concentrate for lactating/pregnant does",
        "vaccination": ["PPR (annual)", "Enterotoxaemia (annual)"],
        "deworm_frequency_months": 3,
    },
    "poultry": {
        "feed_ratio": "free-range foraging + grain/kitchen-waste supplement, or layer/broiler feed if semi-commercial",
        "vaccination": ["Ranikhet/Newcastle disease", "Fowl Pox"],
        "deworm_frequency_months": 3,
    },
    "bee": {
        "feed_ratio": "natural forage; sugar-syrup supplement only in dearth periods",
        "vaccination": [],
        "deworm_frequency_months": 0,
    },
}

SOIL_NORMALIZATION = {
    "black soil": "black", "red soil": "red", "alluvial soil": "alluvial",
    "loamy soil": "loamy", "sandy soil": "sandy", "clay soil": "clay-loam", "laterite soil": "red",
}


def normalize_soil(soil_text: str | None) -> str | None:
    if not soil_text:
        return None
    key = soil_text.strip().lower()
    return SOIL_NORMALIZATION.get(key, key)
