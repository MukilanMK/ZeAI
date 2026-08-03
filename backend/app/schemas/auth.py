from pydantic import BaseModel, EmailStr, Field

from app.models.user import FarmerType


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = None
    password: str = Field(min_length=6, max_length=128)
    farmer_type: FarmerType | None = None
    preferred_language: str = "en"
    state: str | None = None
    district: str | None = None
    village: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


from app.schemas.user import UserOut  # noqa: E402

TokenResponse.model_rebuild()
