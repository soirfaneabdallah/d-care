# Fichier : backend/app/schemas/medical/medical_condition.py

from datetime import date

from pydantic import Field

from app.models import MedicalConditionSeverity, MedicalConditionStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalConditionCreate(BaseSchema):
    medical_record_id: str
    name: str = Field(min_length=1, max_length=200)
    code: str | None = Field(default=None, max_length=100)
    description: str | None = None
    severity: MedicalConditionSeverity
    diagnosed_at: date


class MedicalConditionUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    code: str | None = Field(default=None, max_length=100)
    description: str | None = None
    status: MedicalConditionStatus | None = None
    severity: MedicalConditionSeverity | None = None
    diagnosed_at: date | None = None
    resolved_at: date | None = None


class MedicalConditionResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    name: str
    code: str | None = None
    description: str | None = None
    status: MedicalConditionStatus
    severity: MedicalConditionSeverity
    diagnosed_at: date
    resolved_at: date | None = None
    diagnosed_by_user_id: str
