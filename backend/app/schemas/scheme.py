from pydantic import BaseModel, ConfigDict


class SchemeCreate(BaseModel):
    name: str
    level: str = "central"
    state: str | None = None
    category: str
    description: str
    eligibility: str
    benefits: str
    application_process: str
    target_farmer_types: list | None = None
    official_url: str | None = None


class SchemeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    level: str
    state: str | None
    category: str
    description: str
    eligibility: str
    benefits: str
    application_process: str
    target_farmer_types: list | None
    official_url: str | None
