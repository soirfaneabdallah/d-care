# Fichier : backend/app/schemas/medical/care_relationship.py

from datetime import datetime

from app.models import CareRelationshipStatus, CareRelationshipType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class CareRelationshipCreate(BaseSchema):
    patient_id: str
    professional_id: str
    organization_id: str | None = None
    relationship_type: CareRelationshipType
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class CareRelationshipResponse(UUIDSchema, TimestampSchema):
    patient_id: str
    professional_id: str
    organization_id: str | None = None
    relationship_type: CareRelationshipType
    status: CareRelationshipStatus
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    authorized_by_user_id: str | None = None
    authorized_at: datetime | None = None
