from datetime import datetime

from pydantic import BaseModel


class WeatherOut(BaseModel):
    location_key: str
    current: dict
    forecast: list
    alerts: list | None
    fetched_at: datetime
    source: str
