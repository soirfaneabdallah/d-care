# Fichier : backend/app/schemas/medical/consultation.py

from datetime import datetime

from app.models import ConsultationStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class ConsultationCreate(BaseSchema):
    appointment_id: str | None = None
    patient_id: str
    professional_id: str
    organization_id: str | None = None


class ConsultationStatusUpdate(BaseSchema):
    status: ConsultationStatus
    ended_at: datetime | None = None


class ConsultationResponse(UUIDSchema, TimestampSchema):
    appointment_id: str | None = None
    patient_id: str
    professional_id: str
    organization_id: str | None = None
    status: ConsultationStatus
    started_at: datetime
    ended_at: datetime | None = None
    created_by_user_id: str
