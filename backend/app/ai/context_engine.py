"""Context Engine: gathers everything the Recommendation Engine needs to reason —
weather, farm/soil profile, crop history, user profile, and the current turn's
extracted entities — into one structured object. This is what makes the platform a
decision-support system rather than a stateless Q&A bot: the same question answered
for two different farmers, with different soil/location/history, can (and should)
yield different recommendations.
"""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.models.crop import CropRecord
from app.models.farm import Farm
from app.models.recommendation import Recommendation
from app.models.user import User
from app.models.weather_cache import WeatherCache


@dataclass
class FarmerContext:
    user: User
    farm: Farm | None
    active_crops: list[CropRecord] = field(default_factory=list)
    recent_recommendations: list[Recommendation] = field(default_factory=list)
    weather: dict | None = None
    turn_entities: dict = field(default_factory=dict)

    def location_key(self) -> str:
        if self.farm and self.farm.district and self.farm.state:
            return f"{self.farm.district},{self.farm.state}".lower()
        if self.user.district and self.user.state:
            return f"{self.user.district},{self.user.state}".lower()
        return "default"

    def soil_type(self) -> str | None:
        if self.turn_entities.get("soil"):
            return self.turn_entities["soil"][0]
        return self.farm.soil_type if self.farm else None

    def water_source(self) -> str | None:
        if self.turn_entities.get("water_source"):
            return self.turn_entities["water_source"][0]
        return self.farm.water_source if self.farm else None

    def farming_practice_preference(self) -> str:
        return self.farm.farming_practice if self.farm else "conventional"

    def as_dict(self) -> dict:
        """Flat, JSON-safe snapshot used in the recommendation's reasoning_trace."""
        return {
            "farmer_type": self.user.farmer_type.value if self.user.farmer_type else None,
            "location": self.location_key(),
            "farm_name": self.farm.name if self.farm else None,
            "soil_type": self.soil_type(),
            "water_source": self.water_source(),
            "farming_practice_preference": self.farming_practice_preference(),
            "active_crops": [c.crop_name for c in self.active_crops],
            "weather_summary": self.weather.get("current") if self.weather else None,
            "entities_this_turn": self.turn_entities,
        }


def build_context(db: Session, user: User, farm_id: str | None, entities: dict) -> FarmerContext:
    farm: Farm | None = None
    if farm_id:
        farm = db.get(Farm, farm_id)
    elif user.farms:
        farm = user.farms[0]

    active_crops: list[CropRecord] = []
    if farm:
        active_crops = (
            db.query(CropRecord)
            .filter(CropRecord.farm_id == farm.id, CropRecord.status == "active")
            .all()
        )

    recent_recommendations = (
        db.query(Recommendation)
        .filter(Recommendation.user_id == user.id)
        .order_by(Recommendation.created_at.desc())
        .limit(5)
        .all()
    )

    ctx = FarmerContext(
        user=user,
        farm=farm,
        active_crops=active_crops,
        recent_recommendations=recent_recommendations,
        turn_entities=entities,
    )

    weather_row = (
        db.query(WeatherCache).filter(WeatherCache.location_key == ctx.location_key()).first()
    )
    if weather_row:
        ctx.weather = {
            "current": weather_row.current,
            "forecast": weather_row.forecast,
            "alerts": weather_row.alerts,
        }

    return ctx
