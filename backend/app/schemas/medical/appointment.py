# Fichier : backend/app/schemas/medical/appointment.py

from datetime import datetime

from pydantic import Field, model_validator

from app.models import AppointmentStatus, AppointmentType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class AppointmentCreate(BaseSchema):
    patient_id: str
    professional_id: str
    organization_id: str | None = None
    appointment_type: AppointmentType
    scheduled_start: datetime
    scheduled_end: datetime
    administrative_note: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def validate_schedule(self):
        if self.scheduled_end <= self.scheduled_start:
            raise ValueError("La fin doit être postérieure au début.")
        return self


class AppointmentUpdate(BaseSchema):
    professional_id: str | None = None
    organization_id: str | None = None
    appointment_type: AppointmentType | None = None
    scheduled_start: datetime | None = None
    scheduled_end: datetime | None = None
    administrative_note: str | None = Field(default=None, max_length=2000)


class AppointmentStatusUpdate(BaseSchema):
    status: AppointmentStatus
    cancellation_reason: str | None = Field(default=None, max_length=1000)


class AppointmentResponse(UUIDSchema, TimestampSchema):
    patient_id: str
    professional_id: str
    organization_id: str | None = None
    appointment_type: AppointmentType
    status: AppointmentStatus
    scheduled_start: datetime
    scheduled_end: datetime
    administrative_note: str | None = None
    cancellation_reason: str | None = None
    created_by_user_id: str
