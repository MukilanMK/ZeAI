from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LivestockCreate(BaseModel):
    animal_type: str
    breed: str | None = None
    count: int = 1
    age_months: int | None = None
    avg_yield_per_day: float | None = None
    health_status: str = "healthy"


class LivestockUpdate(BaseModel):
    count: int | None = None
    age_months: int | None = None
    avg_yield_per_day: float | None = None
    health_status: str | None = None


class LivestockOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    owner_id: str
    animal_type: str
    breed: str | None
    count: int
    age_months: int | None
    avg_yield_per_day: float | None
    health_status: str
    created_at: datetime
