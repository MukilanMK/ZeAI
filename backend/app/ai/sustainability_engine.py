"""Sustainability Engine — scores a RecommendationDraft 0-100 and settles its final
practice_type (organic | chemical | integrated). Runs strictly after the
Recommendation Engine and before the LLM explanation step, per the pipeline order in
the spec: Recommendation Engine -> Sustainability Engine -> LLM.

The rubric below is a transparent, additive point system rather than a trained model
— defensible for an MVP where no labeled sustainability-outcome dataset exists yet,
and it keeps every point of the score traceable in `breakdown` for the explainability
requirement.
"""
from dataclasses import dataclass

from app.ai.context_engine import FarmerContext
from app.ai.recommendation_engine import RecommendationDraft

PRACTICE_BASE_SCORE = {"organic": 78, "integrated": 60, "chemical": 32}

WATER_EFFICIENT_SOURCES = {"drip irrigation", "sprinkler"}


@dataclass
class SustainabilityResult:
    practice_type: str
    score: float
    breakdown: dict[str, float]


def score_recommendation(draft: RecommendationDraft, context: FarmerContext) -> SustainabilityResult:
    practice_type = draft.practice_hint if draft.practice_hint in PRACTICE_BASE_SCORE else "integrated"
    breakdown: dict[str, float] = {}

    base = PRACTICE_BASE_SCORE[practice_type]
    breakdown["base_practice_score"] = base

    water_source = context.water_source()
    if water_source in WATER_EFFICIENT_SOURCES:
        breakdown["water_efficient_irrigation"] = 10
    elif draft.category == "irrigation" and draft.key_facts.get("method") in ("drip", "sprinkler"):
        breakdown["water_efficient_irrigation_recommended"] = 8
    else:
        breakdown["water_efficient_irrigation"] = 0

    if context.farm and context.farm.soil_type:
        breakdown["soil_data_available"] = 5
    else:
        breakdown["soil_data_available"] = 0

    organic_inputs_used = draft.category == "fertilizer" and practice_type in ("organic", "integrated")
    if organic_inputs_used:
        breakdown["organic_nutrient_inputs"] = 8
    else:
        breakdown["organic_nutrient_inputs"] = 0

    if draft.category == "disease" and practice_type == "organic":
        breakdown["biological_pest_control"] = 7
    else:
        breakdown["biological_pest_control"] = 0

    if context.active_crops:
        breakdown["crop_history_tracked"] = 3
    else:
        breakdown["crop_history_tracked"] = 0

    raw_score = sum(breakdown.values())
    score = max(0.0, min(100.0, raw_score))

    return SustainabilityResult(practice_type=practice_type, score=round(score, 1), breakdown=breakdown)
