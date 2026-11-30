
# Fichier : backend/app/schemas/medical/medical_allergy.py

from datetime import datetime

from pydantic import Field

from app.models import AllergySeverity, MedicalAllergyStatus
from app.schemas.common import UUIDSchema, TimestampSchema


class MedicalAllergyBase(UUIDSchema):
    substance: str = Field(min_length=1, max_length=255)
    reaction: str | None = None
    severity: AllergySeverity
    status: MedicalAllergyStatus = MedicalAllergyStatus.ACTIVE
    notes: str | None = None


class MedicalAllergyCreate(MedicalAllergyBase):
    medical_record_id: str


class MedicalAllergyUpdate(UUIDSchema):
    substance: str | None = Field(default=None, min_length=1, max_length=255)
    reaction: str | None = None
    severity: AllergySeverity | None = None
    status: MedicalAllergyStatus | None = None
    notes: str | None = None


class MedicalAllergyResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    substance: str
    reaction: str | None
    severity: AllergySeverity
    status: MedicalAllergyStatus
    notes: str | None
    recorded_by_user_id: str
    recorded_at: datetime
