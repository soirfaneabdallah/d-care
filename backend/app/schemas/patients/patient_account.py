# Fichier : backend/app/schemas/patients/patient_account.py

from datetime import datetime

from app.models import PatientAccountRelationship, PatientAccountStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class PatientAccountCreate(BaseSchema):
    patient_id: str
    user_id: str
    relationship_type: PatientAccountRelationship


class PatientAccountStatusUpdate(BaseSchema):
    status: PatientAccountStatus


class PatientAccountResponse(UUIDSchema, TimestampSchema):
    patient_id: str
    user_id: str
    relationship_type: PatientAccountRelationship
    status: PatientAccountStatus
    verified_by_user_id: str | None = None
    verified_at: datetime | None = None
    revoked_at: datetime | None = None
