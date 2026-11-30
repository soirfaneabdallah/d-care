# Fichier : backend/app/schemas/medical/treatment.py

from datetime import date

from pydantic import Field

from app.models import TreatmentStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class TreatmentCreate(BaseSchema):
    medical_record_id: str
    prescription_id: str | None = None
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    notes: str | None = None


class TreatmentUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TreatmentStatus | None = None
    start_date: date | None = None
    end_date: date | None = None
    notes: str | None = None


class TreatmentResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    prescription_id: str | None = None
    name: str
    description: str | None = None
    status: TreatmentStatus
    start_date: date | None = None
    end_date: date | None = None
    responsible_user_id: str
    notes: str | None = None
