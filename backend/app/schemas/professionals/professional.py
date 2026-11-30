# Fichier : backend/app/schemas/professionals/professional.py

from datetime import datetime

from pydantic import Field

from app.models import (
    ProfessionalStatus,
    ProfessionalType,
    SpecialtyVerificationStatus,
)
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class ProfessionalCreate(BaseSchema):
    user_id: str
    professional_number: str = Field(min_length=1, max_length=100)
    profession: ProfessionalType
    other_profession: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=255)
    issuing_authority: str | None = Field(default=None, max_length=255)


class ProfessionalUpdate(BaseSchema):
    professional_number: str | None = Field(default=None, min_length=1, max_length=100)
    profession: ProfessionalType | None = None
    other_profession: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=255)
    issuing_authority: str | None = Field(default=None, max_length=255)


class ProfessionalStatusUpdate(BaseSchema):
    verification_status: ProfessionalStatus


class ProfessionalResponse(UUIDSchema, TimestampSchema):
    user_id: str
    professional_number: str
    profession: ProfessionalType
    other_profession: str | None = None
    qualification: str | None = None
    issuing_authority: str | None = None
    verification_status: ProfessionalStatus
    verified_at: datetime | None = None


class SpecialtyCreate(BaseSchema):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None


class SpecialtyResponse(UUIDSchema):
    code: str
    name: str
    description: str | None = None
    created_at: datetime


class ProfessionalSpecialtyCreate(BaseSchema):
    professional_id: str
    specialty_id: str


class ProfessionalSpecialtyStatusUpdate(BaseSchema):
    verification_status: SpecialtyVerificationStatus


class ProfessionalSpecialtyResponse(UUIDSchema):
    professional_id: str
    specialty_id: str
    verification_status: SpecialtyVerificationStatus
    verified_at: datetime | None = None
    created_at: datetime
