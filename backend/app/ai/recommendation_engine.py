"""The Recommendation Engine — the actual decision-maker.

This module NEVER calls an LLM. Every recommendation is produced by deterministic
rules over structured knowledge tables (app.ai.knowledge_tables) combined with the
farmer's live context (app.ai.context_engine). The LLM's only job, downstream in
app.ai.pipeline, is to turn a RecommendationDraft into fluent multilingual prose —
see app/ai/llm/prompts.py for that boundary.

Each `_recommend_*` function returns a RecommendationDraft with a `reasoning_trace`
recording exactly which rule fired and which inputs drove it, so every recommendation
this platform makes is auditable ("explainable AI" from the spec), not a black box.
"""
from dataclasses import dataclass, field

from app.ai.context_engine import FarmerContext
from app.ai.knowledge_tables import (
    CROP_PROFILES,
    DISEASE_MANAGEMENT,
    IRRIGATION_SUITABILITY,
    LIVESTOCK_GUIDANCE,
    normalize_soil,
)

LIVESTOCK_ALIASES = {
    "cow": "cattle", "cattle": "cattle", "buffalo": "buffalo",
    "goat": "goat", "sheep": "goat",
    "poultry": "poultry", "chicken": "poultry", "hen": "poultry", "duck": "poultry",
    "bee": "bee", "beekeeping": "bee",
}


@dataclass
class RecommendationDraft:
    category: str
    title: str
    summary: str
    reasoning_trace: dict
    confidence: float
    practice_hint: str = "integrated"  # organic | chemical | integrated — feeds sustainability_engine
    key_facts: dict = field(default_factory=dict)


def _first_or_none(entities: dict, key: str) -> str | None:
    values = entities.get(key)
    return values[0] if values else None


def _resolve_crop(entities: dict, context: FarmerContext) -> str | None:
    crop = _first_or_none(entities, "crop")
    if crop:
        return crop
    if context.active_crops:
        return context.active_crops[0].crop_name
    return None


def _recommend_crop(entities: dict, context: FarmerContext) -> RecommendationDraft:
    crop = _resolve_crop(entities, context)
    soil = normalize_soil(context.soil_type())
    rules_fired = []

    if crop and crop in CROP_PROFILES:
        profile = CROP_PROFILES[crop]
        rules_fired.append(f"crop_profile_lookup:{crop}")

        soil_ok = soil is None or soil in profile["suitable_soils"] or not profile["suitable_soils"]
        if soil and not soil_ok:
            rules_fired.append("soil_mismatch_warning")
            summary = (
                f"{crop.title()} is usually grown on {', '.join(profile['suitable_soils'])} soils, but your "
                f"farm is recorded as {soil}. It can still be grown with extra organic matter and drainage "
                f"management, but expect a yield penalty versus a better-matched soil."
            )
            confidence = 0.55
        else:
            rules_fired.append("soil_match_confirmed")
            summary = (
                f"{crop.title()} is well suited to your farm's soil profile. Recommended crop duration is "
                f"about {profile['duration_days']} days, best sown in the {'/'.join(profile['seasons'])} season(s), "
                f"with {profile['water_need']} water requirement."
            )
            confidence = 0.85

        return RecommendationDraft(
            category="crop",
            title=f"Crop Suitability: {crop.title()}",
            summary=summary,
            reasoning_trace={"rules_fired": rules_fired, "inputs_used": {"crop": crop, "soil": soil}},
            confidence=confidence,
            key_facts={"crop": crop, "profile": profile},
        )

    # No specific crop named -> suggest suitable crops for this farm's soil/water
    water_source = context.water_source()
    candidates = []
    for name, profile in CROP_PROFILES.items():
        if soil and profile["suitable_soils"] and soil not in profile["suitable_soils"]:
            continue
        candidates.append(name)
    rules_fired.append("soil_filtered_crop_suggestion")

    if candidates:
        summary = (
            f"Based on your farm's {soil or 'recorded'} soil, suitable crop options include "
            f"{', '.join(c.title() for c in candidates[:4])}. Tell me which one you're considering for "
            f"detailed sowing, fertilizer, and irrigation guidance."
        )
        confidence = 0.5
    else:
        summary = (
            "I don't have enough farm detail yet to narrow down a crop suggestion — add your soil type "
            "and water source in My Farm for a personalized recommendation."
        )
        confidence = 0.2

    return RecommendationDraft(
        category="crop",
        title="Suggested Crops For Your Farm",
        summary=summary,
        reasoning_trace={"rules_fired": rules_fired, "inputs_used": {"soil": soil, "water_source": water_source}},
        confidence=confidence,
        key_facts={"candidates": candidates},
    )


def _recommend_fertilizer(entities: dict, context: FarmerContext) -> RecommendationDraft:
    crop = _resolve_crop(entities, context)
    practice = context.farming_practice_preference()
    area = context.farm.area_acres if context.farm and context.farm.area_acres else 1.0
    rules_fired = []

    if not crop or crop not in CROP_PROFILES:
        return RecommendationDraft(
            category="fertilizer",
            title="Fertilizer Guidance",
            summary=(
                "Tell me which crop you'd like fertilizer guidance for — dose and timing vary significantly "
                "by crop."
            ),
            reasoning_trace={"rules_fired": ["missing_crop"], "inputs_used": {}},
            confidence=0.15,
        )

    dose = CROP_PROFILES[crop]["npk_kg_per_acre"]
    n, p, k = dose["n"] * area, dose["p"] * area, dose["k"] * area
    rules_fired.append(f"npk_dose_lookup:{crop}")

    if practice == "organic":
        rules_fired.append("organic_practice_override")
        summary = (
            f"For organic {crop} on {area:.1f} acre(s), replace chemical NPK with 5-10 tonnes/acre of compost "
            f"or vermicompost plus a biofertilizer seed treatment (Rhizobium/Azospirillum/PSB as suited to the "
            f"crop). Apply organic manure as basal dose 2-3 weeks before sowing."
        )
        practice_hint = "organic"
        confidence = 0.75
    elif practice == "integrated":
        rules_fired.append("integrated_practice_split")
        organic_share_n = n * 0.35
        chem_n = n - organic_share_n
        summary = (
            f"For integrated {crop} on {area:.1f} acre(s): meet about {organic_share_n:.0f} kg of nitrogen "
            f"from farmyard manure/compost plus a biofertilizer seed treatment, and the remaining "
            f"{chem_n:.0f} kg N, {p:.0f} kg P, {k:.0f} kg K from chemical fertilizer, split across "
            f"basal, tillering, and flowering stages."
        )
        practice_hint = "integrated"
        confidence = 0.8
    else:
        rules_fired.append("chemical_full_dose")
        summary = (
            f"For {crop} on {area:.1f} acre(s), apply approximately {n:.0f} kg Nitrogen, {p:.0f} kg "
            f"Phosphorus, and {k:.0f} kg Potassium per season. Apply full P and K plus one-third N as basal "
            f"dose, then split the remaining N across two top-dressings at tillering and flowering."
        )
        practice_hint = "chemical"
        confidence = 0.8

    return RecommendationDraft(
        category="fertilizer",
        title=f"Fertilizer Plan: {crop.title()}",
        summary=summary,
        reasoning_trace={
            "rules_fired": rules_fired,
            "inputs_used": {"crop": crop, "area_acres": area, "practice_preference": practice},
        },
        confidence=confidence,
        practice_hint=practice_hint,
        key_facts={"npk_total": {"n": round(n, 1), "p": round(p, 1), "k": round(k, 1)}},
    )


def _recommend_disease(entities: dict, context: FarmerContext) -> RecommendationDraft:
    disease = _first_or_none(entities, "disease_pest")
    crop = _resolve_crop(entities, context)
    practice = context.farming_practice_preference()

    if not disease or disease not in DISEASE_MANAGEMENT:
        return RecommendationDraft(
            category="disease",
            title="Pest / Disease Guidance",
            summary=(
                "Describe the symptoms (e.g. leaf spots, wilting, insects on leaves) and which crop is "
                "affected, so I can identify the likely issue and suggest management steps."
            ),
            reasoning_trace={"rules_fired": ["missing_or_unrecognized_symptom"], "inputs_used": {"disease": disease}},
            confidence=0.15,
        )

    info = DISEASE_MANAGEMENT[disease]
    prefer_organic = practice in ("organic", "integrated")
    action = info["organic_action"] if prefer_organic else info["chemical_action"]
    other_action = info["chemical_action"] if prefer_organic else info["organic_action"]

    summary = (
        f"This matches {disease} ({info['type']}), a {info['severity']}-severity issue in {', '.join(info['crops'])}. "
        f"Recommended action: {action} If the issue persists or spreads rapidly, an alternative is: {other_action}"
    )

    return RecommendationDraft(
        category="disease",
        title=f"Management Plan: {disease.title()}" + (f" in {crop.title()}" if crop else ""),
        summary=summary,
        reasoning_trace={
            "rules_fired": [f"disease_lookup:{disease}", "practice_aligned_action_selected"],
            "inputs_used": {"disease": disease, "crop": crop, "practice_preference": practice},
        },
        confidence=0.75 if not crop or crop in info["crops"] else 0.55,
        practice_hint="organic" if prefer_organic else "chemical",
        key_facts={"disease_info": info},
    )


def _recommend_irrigation(entities: dict, context: FarmerContext) -> RecommendationDraft:
    crop = _resolve_crop(entities, context)
    water_source = context.water_source()
    profile = CROP_PROFILES.get(crop) if crop else None
    water_need = profile["water_need"] if profile else None

    best_method, best_info = None, None
    for method, info in IRRIGATION_SUITABILITY.items():
        if crop and crop in info["best_crops"]:
            best_method, best_info = method, info
            break
    if not best_method and water_need:
        for method, info in IRRIGATION_SUITABILITY.items():
            if water_need in info["best_for_water_need"]:
                best_method, best_info = method, info
                break
    if not best_method:
        best_method, best_info = "drip", IRRIGATION_SUITABILITY["drip"]

    method_label = {"drip": "Drip irrigation", "sprinkler": "Sprinkler irrigation", "awd_flood": "Alternate Wetting and Drying (controlled flood)"}[best_method]

    summary = (
        f"{method_label} is the best-fit irrigation method"
        + (f" for {crop.title()}" if crop else "")
        + f", typically saving around {best_info['water_saving_pct']}% water versus conventional flood "
        f"irrigation while maintaining yield."
        + (f" Since your farm uses {water_source}, plan the system layout around that source's flow rate." if water_source else "")
    )

    return RecommendationDraft(
        category="irrigation",
        title=f"Irrigation Recommendation: {method_label}",
        summary=summary,
        reasoning_trace={
            "rules_fired": [f"irrigation_method_match:{best_method}"],
            "inputs_used": {"crop": crop, "water_need": water_need, "water_source": water_source},
        },
        confidence=0.7 if crop else 0.45,
        key_facts={"method": best_method, "water_saving_pct": best_info["water_saving_pct"]},
    )


def _recommend_livestock(entities: dict, context: FarmerContext) -> RecommendationDraft:
    raw = _first_or_none(entities, "livestock")
    animal = LIVESTOCK_ALIASES.get(raw) if raw else None

    if not animal or animal not in LIVESTOCK_GUIDANCE:
        return RecommendationDraft(
            category="livestock",
            title="Livestock Guidance",
            summary="Which animal would you like guidance on — cattle, buffalo, goat, poultry, or beekeeping?",
            reasoning_trace={"rules_fired": ["missing_animal_type"], "inputs_used": {"raw_entity": raw}},
            confidence=0.15,
        )

    info = LIVESTOCK_GUIDANCE[animal]
    vaccines = ", ".join(info["vaccination"]) if info["vaccination"] else "no routine vaccination schedule"
    deworm = f"every {info['deworm_frequency_months']} months" if info["deworm_frequency_months"] else "not applicable"

    summary = (
        f"For {animal}: feed ratio guidance is {info['feed_ratio']}. Vaccination schedule: {vaccines}. "
        f"Deworming: {deworm}. Consistent housing hygiene is the single biggest lever against disease loss."
    )

    return RecommendationDraft(
        category="livestock",
        title=f"Livestock Advisory: {animal.title()}",
        summary=summary,
        reasoning_trace={"rules_fired": [f"livestock_guidance_lookup:{animal}"], "inputs_used": {"animal": animal}},
        confidence=0.8,
        key_facts={"guidance": info},
    )


def _recommend_sustainability(entities: dict, context: FarmerContext) -> RecommendationDraft:
    practice = context.farming_practice_preference()
    crop = _resolve_crop(entities, context)

    suggestions = []
    if practice == "chemical" or practice == "conventional":
        suggestions.append("blend in organic matter (compost/FYM) to cover 25-50% of nitrogen need")
        suggestions.append("adopt need-based pest monitoring (pheromone traps) instead of calendar spraying")
    if context.water_source() not in ("drip irrigation",):
        suggestions.append("consider drip/AWD irrigation to cut water use 20-40%")
    if not context.farm or not context.farm.soil_type:
        suggestions.append("get a soil test done to avoid over/under-fertilization")

    summary = (
        "Your current practice is recorded as "
        f"{practice}. To move toward a higher sustainability score: " + "; ".join(suggestions) + "."
        if suggestions
        else "Your recorded practices already align well with the sustainability rubric — keep monitoring soil health periodically."
    )

    return RecommendationDraft(
        category="sustainability",
        title="Sustainability Action Plan",
        summary=summary,
        reasoning_trace={
            "rules_fired": ["sustainability_gap_analysis"],
            "inputs_used": {"practice": practice, "crop": crop, "water_source": context.water_source()},
        },
        confidence=0.65,
        practice_hint="integrated",
        key_facts={"suggestions": suggestions},
    )


def _recommend_general(intent: str, entities: dict, context: FarmerContext) -> RecommendationDraft:
    labels = {
        "weather": ("Weather Outlook", "Check the Weather module for your farm's live forecast and alerts."),
        "government_scheme": ("Government Scheme Guidance", "Check Government Schemes for programs matching your farmer type and state."),
        "market": ("Market Price Guidance", "Check Market Prices for the latest mandi rates near you."),
        "general": ("General Advisory", "I can help with crop, fertilizer, irrigation, disease, livestock, market, weather, or scheme questions — ask away."),
    }
    title, summary = labels.get(intent, labels["general"])
    return RecommendationDraft(
        category=intent if intent in labels else "general",
        title=title,
        summary=summary,
        reasoning_trace={"rules_fired": [f"informational_intent:{intent}"], "inputs_used": context.as_dict()},
        confidence=0.4,
    )


DISPATCH = {
    "crop": _recommend_crop,
    "fertilizer": _recommend_fertilizer,
    "disease": _recommend_disease,
    "irrigation": _recommend_irrigation,
    "livestock": _recommend_livestock,
    "sustainability": _recommend_sustainability,
}


def generate_recommendation(intent: str, entities: dict, context: FarmerContext) -> RecommendationDraft:
    handler = DISPATCH.get(intent)
    if handler is None:
        return _recommend_general(intent, entities, context)
    return handler(entities, context)
