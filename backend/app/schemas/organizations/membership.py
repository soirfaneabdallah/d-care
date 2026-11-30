# Fichier : backend/app/schemas/organizations/membership.py

from datetime import datetime

from app.models import MembershipStatus, OrganizationRole
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MembershipCreate(BaseSchema):
    professional_id: str
    organization_id: str
    role: OrganizationRole
    starts_at: datetime | None = None


class MembershipUpdate(BaseSchema):
    role: OrganizationRole | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class MembershipStatusUpdate(BaseSchema):
    status: MembershipStatus


class MembershipResponse(UUIDSchema, TimestampSchema):
    professional_id: str
    organization_id: str
    role: OrganizationRole
    status: MembershipStatus
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    approved_by_user_id: str | None = None
    approved_at: datetime | None = None
