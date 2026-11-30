# Fichier : backend/app/schemas/patients/patient.py

from datetime import date

from pydantic import Field

from app.models import PatientStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class PatientCreate(BaseSchema):
    medical_record_number: str = Field(min_length=1, max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    date_of_birth: date | None = None
    sex: str | None = Field(default=None, max_length=30)
    phone_number: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)


class PatientUpdate(BaseSchema):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    date_of_birth: date | None = None
    sex: str | None = Field(default=None, max_length=30)
    phone_number: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)


class PatientStatusUpdate(BaseSchema):
    status: PatientStatus


class PatientResponse(UUIDSchema, TimestampSchema):
    medical_record_number: str
    first_name: str
    last_name: str
    date_of_birth: date | None = None
    sex: str | None = None
    phone_number: str | None = None
    address: str | None = None
    status: PatientStatus
    is_active: bool
