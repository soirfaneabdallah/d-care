# Fichier : backend/app/schemas/medical/medical_prescription.py

from datetime import datetime

from pydantic import Field

from app.models import MedicalPrescriptionStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalPrescriptionCreate(BaseSchema):
    medical_record_id: str
    consultation_id: str | None = None
    prescription_number: str = Field(min_length=1, max_length=100)
    instructions: str | None = None
    valid_until: datetime | None = None


class MedicalPrescriptionUpdate(BaseSchema):
    instructions: str | None = None
    valid_until: datetime | None = None


class MedicalPrescriptionStatusUpdate(BaseSchema):
    status: MedicalPrescriptionStatus
    cancellation_reason: str | None = None


class MedicalPrescriptionResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    consultation_id: str | None = None
    prescription_number: str
    status: MedicalPrescriptionStatus
    instructions: str | None = None
    prescribed_by_user_id: str
    issued_at: datetime | None = None
    valid_until: datetime | None = None
    cancelled_at: datetime | None = None
    cancellation_reason: str | None = None
