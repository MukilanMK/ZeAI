from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MarketPriceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    commodity: str
    variety: str | None
    market_name: str
    state: str
    district: str | None
    min_price: float
    max_price: float
    modal_price: float
    unit: str
    price_date: datetime
    source: str
