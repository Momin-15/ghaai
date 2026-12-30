from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    email: str
    password: str


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class FieldIn(BaseModel):
    name: str
    crop: str
    area: float
    location: str


class FieldOut(FieldIn):
    id: str


class ObservationIn(BaseModel):
    photo_id: str
    weed_name: str
    severity: str
    notes: Optional[str] = ""


class ObservationOut(ObservationIn):
    id: str
    field_id: str
    created_at: datetime
    ai_suggested: bool = False
    ai_confidence: Optional[float] = None
    ai_confirmed: bool = False


class ObservationPage(BaseModel):
    items: list[ObservationOut]
    page: int
    page_size: int
    has_next: bool


class TreatmentIn(BaseModel):
    herbicide: str
    date: str
    area_treated: float


class IdentifyIn(BaseModel):
    photo_id: str
