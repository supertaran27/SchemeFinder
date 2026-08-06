from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Gender = Literal["female", "male", "other", "prefer_not_to_say"]


class PhoneRequest(BaseModel):
    phone: str = Field(min_length=8, max_length=20)

    @field_validator("phone")
    @classmethod
    def clean_phone(cls, value: str) -> str:
        clean = "".join(character for character in value if character.isdigit() or character == "+")
        if len(clean.replace("+", "")) < 8:
            raise ValueError("Enter a valid phone number")
        return clean


class VerifyOtpRequest(PhoneRequest):
    otp: str = Field(pattern=r"^\d{6}$")
    pin: str = Field(pattern=r"^\d{4}$")
    name: str | None = Field(default=None, max_length=80)


class LoginRequest(PhoneRequest):
    pin: str = Field(pattern=r"^\d{4}$")


class UserProfileInput(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    age: int = Field(ge=0, le=120)
    gender: Gender
    state: str = Field(min_length=2, max_length=80)
    occupation: str = Field(min_length=2, max_length=80)
    annual_income: int = Field(ge=0, le=100_000_000)
    tags: list[str] = Field(default_factory=list, max_length=12)

    @field_validator("gender", mode="before")
    @classmethod
    def normalise_gender(cls, value: str) -> str:
        return value.strip().casefold() if isinstance(value, str) else value

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, value: list[str]) -> list[str]:
        return sorted({tag.strip().lower() for tag in value if tag.strip()})


class EligibilityRules(BaseModel):
    min_age: int | None = Field(default=None, ge=0)
    max_age: int | None = Field(default=None, ge=0)
    max_income: int | None = Field(default=None, ge=0)
    allowed_states: list[str] = Field(default_factory=list)
    allowed_genders: list[Gender] = Field(default_factory=list)
    required_tags: list[str] = Field(default_factory=list)


class Scheme(BaseModel):
    id: str
    title: str
    short_description: str
    description: str
    deadline: str
    official_url: str
    required_documents: list[str]
    eligibility: EligibilityRules
    active: bool = True
    data_status: Literal["prototype_demo", "verified_official"] = "prototype_demo"
    updated_at: datetime | None = None


class ToggleSavedRequest(BaseModel):
    scheme_id: str = Field(min_length=1)


class SavedStatusRequest(BaseModel):
    application_status: Literal["saved", "applied"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class PaginatedResponse(BaseModel):
    items: list[dict]
    page: int
    limit: int
    total: int
