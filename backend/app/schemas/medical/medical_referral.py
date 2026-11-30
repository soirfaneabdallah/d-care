# Fichier : backend/app/schemas/medical/medical_referral.py

from datetime import datetime

from pydantic import Field

from app.models import MedicalReferralStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalReferralCreate(BaseSchema):
    medical_record_id: str
    consultation_id: str | None = None
    target_professional_id: str | None = None
    target_organization_id: str | None = None
    reason: str = Field(min_length=1, max_length=2000)
    clinical_information: str | None = None


class MedicalReferralResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    consultation_id: str | None = None
    referring_professional_id: str
    target_professional_id: str | None = None
    target_organization_id: str | None = None
    reason: str
    clinical_information: str | None = None
    status: MedicalReferralStatus
    referred_at: datetime
    responded_at: datetime | None = None
    completed_at: datetime | None = None
    response_notes: str | None = None


class MedicalReferralDecision(BaseSchema):
    status: MedicalReferralStatus
    response_notes: str | None = None
