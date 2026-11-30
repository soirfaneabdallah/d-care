# Fichier : backend/app/schemas/medical/medical_history.py

from datetime import date

from pydantic import Field

from app.models import MedicalHistoryType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalHistoryCreate(BaseSchema):
    medical_record_id: str
    history_type: MedicalHistoryType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    onset_date: date | None = None
    resolved_date: date | None = None


class MedicalHistoryUpdate(BaseSchema):
    history_type: MedicalHistoryType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    onset_date: date | None = None
    resolved_date: date | None = None


class MedicalHistoryResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    history_type: MedicalHistoryType
    title: str
    description: str | None = None
    onset_date: date | None = None
    resolved_date: date | None = None
    recorded_by_user_id: str
