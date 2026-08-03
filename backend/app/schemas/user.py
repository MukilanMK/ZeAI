from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.user import FarmerType, UserRole


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    email: str
    phone: str | None = None
    role: UserRole
    farmer_type: FarmerType | None = None
    preferred_language: str
    state: str | None = None
    district: str | None = None
    village: str | None = None
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    farmer_type: FarmerType | None = None
    preferred_language: str | None = None
    state: str | None = None
    district: str | None = None
    village: str | None = None
