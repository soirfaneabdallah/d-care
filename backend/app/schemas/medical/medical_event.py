# Fichier : backend/app/schemas/medical/medical_event.py

from datetime import datetime

from pydantic import Field

from app.models import MedicalEventType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalEventCreate(BaseSchema):
    medical_record_id: str
    consultation_id: str | None = None
    organization_id: str | None = None
    event_type: MedicalEventType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    occurred_at: datetime
    ended_at: datetime | None = None


class MedicalEventUpdate(BaseSchema):
    event_type: MedicalEventType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    occurred_at: datetime | None = None
    ended_at: datetime | None = None


class MedicalEventResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    consultation_id: str | None = None
    organization_id: str | None = None
    event_type: MedicalEventType
    title: str
    description: str | None = None
    occurred_at: datetime
    ended_at: datetime | None = None
    recorded_by_user_id: str
