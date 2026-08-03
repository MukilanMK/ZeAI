"""Unit tests for the deterministic decision engine — no DB, no network, no LLM.
These are the tests that matter most for this project: they prove the engine's
output is reproducible and explainable given the same inputs."""
from app.ai.context_engine import FarmerContext
from app.ai.recommendation_engine import generate_recommendation
from app.ai.sustainability_engine import score_recommendation
from app.models.farm import Farm
from app.models.user import FarmerType, User, UserRole


def make_context(**farm_kwargs) -> FarmerContext:
    user = User(
        id="u1", full_name="Test Farmer", email="t@example.com", hashed_password="x",
        role=UserRole.FARMER, farmer_type=FarmerType.SMALL, preferred_language="en",
    )
    farm = Farm(id="f1", owner_id="u1", name="Test Farm", area_acres=2.0, **farm_kwargs)
    return FarmerContext(user=user, farm=farm)


def test_crop_recommendation_matches_suitable_soil():
    context = make_context(soil_type="clay-loam", water_source="canal", farming_practice="conventional")
    draft = generate_recommendation("crop", {"crop": ["rice"]}, context)
    assert draft.category == "crop"
    assert "soil_match_confirmed" in draft.reasoning_trace["rules_fired"]
    assert draft.confidence > 0.7


def test_crop_recommendation_flags_soil_mismatch():
    context = make_context(soil_type="sandy", water_source="borewell", farming_practice="conventional")
    draft = generate_recommendation("crop", {"crop": ["rice"]}, context)
    assert "soil_mismatch_warning" in draft.reasoning_trace["rules_fired"]


def test_fertilizer_recommendation_scales_with_area():
    context = make_context(soil_type="loamy", farming_practice="chemical")
    context.farm.area_acres = 4.0
    draft = generate_recommendation("fertilizer", {"crop": ["wheat"]}, context)
    assert draft.key_facts["npk_total"]["n"] == 48 * 4.0


def test_fertilizer_recommendation_goes_organic_for_organic_practice():
    context = make_context(farming_practice="organic")
    draft = generate_recommendation("fertilizer", {"crop": ["wheat"]}, context)
    assert draft.practice_hint == "organic"
    assert "compost" in draft.summary.lower() or "vermicompost" in draft.summary.lower()


def test_disease_recommendation_prefers_organic_action_for_organic_farm():
    context = make_context(farming_practice="organic")
    draft = generate_recommendation("disease", {"disease_pest": ["aphid"]}, context)
    assert "neem" in draft.summary.lower()


def test_sustainability_score_higher_for_organic_than_chemical():
    organic_ctx = make_context(farming_practice="organic", soil_type="loamy")
    chemical_ctx = make_context(farming_practice="chemical", soil_type="loamy")

    organic_draft = generate_recommendation("fertilizer", {"crop": ["wheat"]}, organic_ctx)
    chemical_draft = generate_recommendation("fertilizer", {"crop": ["wheat"]}, chemical_ctx)

    organic_result = score_recommendation(organic_draft, organic_ctx)
    chemical_result = score_recommendation(chemical_draft, chemical_ctx)

    assert organic_result.score > chemical_result.score
    assert organic_result.practice_type == "organic"
    assert chemical_result.practice_type == "chemical"


def test_missing_crop_yields_low_confidence_prompt():
    context = make_context()
    draft = generate_recommendation("fertilizer", {}, context)
    assert draft.confidence < 0.3
