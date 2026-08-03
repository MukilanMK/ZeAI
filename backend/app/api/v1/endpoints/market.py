from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.market_cache import MarketPrice
from app.models.user import User
from app.schemas.market import MarketPriceOut

router = APIRouter()


@router.get("/prices", response_model=list[MarketPriceOut])
def list_prices(
    commodity: str | None = None,
    state: str | None = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Backed by seeded/cached mandi price data (see scripts/seed_db.py).
    Extension point: replace with a live data.gov.in mandi price API call keyed by
    DATA_GOV_IN_API_KEY, upserting into MarketPrice the same way weather_service
    does for OpenWeather."""
    query = db.query(MarketPrice)
    if commodity:
        query = query.filter(MarketPrice.commodity.ilike(f"%{commodity}%"))
    if state:
        query = query.filter(MarketPrice.state.ilike(f"%{state}%"))
    return query.order_by(MarketPrice.price_date.desc()).limit(limit).all()


@router.get("/commodities", response_model=list[str])
def list_commodities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(MarketPrice.commodity).distinct().all()
    return sorted({r[0] for r in rows})
