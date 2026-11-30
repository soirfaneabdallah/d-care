# Fichier : backend/app/schemas/medical/medical_record.py

from datetime import datetime

from app.models import MedicalRecordStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalRecordCreate(BaseSchema):
    patient_id: str
    record_number: str


class MedicalRecordStatusUpdate(BaseSchema):
    status: MedicalRecordStatus
    closed_at: datetime | None = None


class MedicalRecordResponse(UUIDSchema, TimestampSchema):
    patient_id: str
    record_number: str
    status: MedicalRecordStatus
    opened_by_user_id: str
    opened_at: datetime
    closed_at: datetime | None = None
