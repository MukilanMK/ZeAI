from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.farm import Farm
from app.models.user import User
from app.schemas.weather import WeatherOut
from app.services.weather_service import get_weather

router = APIRouter()


def _resolve_location(db: Session, user: User, farm_id: str | None) -> tuple[str, float | None, float | None]:
    farm = db.get(Farm, farm_id) if farm_id else (user.farms[0] if user.farms else None)
    if farm and farm.district and farm.state:
        return f"{farm.district},{farm.state}".lower(), farm.latitude, farm.longitude
    if user.district and user.state:
        return f"{user.district},{user.state}".lower(), None, None
    return "default", None, None


@router.get("/current", response_model=WeatherOut)
def current_weather(
    farm_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    location_key, lat, lon = _resolve_location(db, current_user, farm_id)
    cache = get_weather(db, location_key, lat, lon)
    return WeatherOut(
        location_key=cache.location_key, current=cache.current, forecast=cache.forecast,
        alerts=cache.alerts, fetched_at=cache.fetched_at, source=cache.source,
    )
