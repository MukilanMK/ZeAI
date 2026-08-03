from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class FarmCreate(BaseModel):
    name: str
    area_acres: float = 0.0
    soil_type: str | None = None
    water_source: str | None = None
    state: str | None = None
    district: str | None = None
    village: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    farming_practice: str = "conventional"


class FarmUpdate(BaseModel):
    name: str | None = None
    area_acres: float | None = None
    soil_type: str | None = None
    water_source: str | None = None
    state: str | None = None
    district: str | None = None
    village: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    farming_practice: str | None = None


class FarmOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    owner_id: str
    name: str
    area_acres: float
    soil_type: str | None
    water_source: str | None
    state: str | None
    district: str | None
    village: str | None
    latitude: float | None
    longitude: float | None
    farming_practice: str
    created_at: datetime


class CropRecordCreate(BaseModel):
    crop_name: str
    variety: str | None = None
    season: str
    sowing_date: date | None = None
    expected_harvest_date: date | None = None
    area_acres: float = 0.0


class CropRecordUpdate(BaseModel):
    status: str | None = None
    yield_quantity_kg: float | None = None
    expected_harvest_date: date | None = None


class CropRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    farm_id: str
    crop_name: str
    variety: str | None
    season: str
    sowing_date: date | None
    expected_harvest_date: date | None
    area_acres: float
    status: str
    yield_quantity_kg: float | None
