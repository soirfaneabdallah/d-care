# Fichier : backend/app/schemas/organizations/organization.py

from pydantic import Field

from app.models import OrganizationStatus, OrganizationType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class OrganizationCreate(BaseSchema):
    name: str = Field(min_length=2, max_length=200)
    organization_type: OrganizationType
    registration_number: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone_number: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    country: str = Field(default="Comores", max_length=100)


class OrganizationUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    organization_type: OrganizationType | None = None
    registration_number: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone_number: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)


class OrganizationStatusUpdate(BaseSchema):
    status: OrganizationStatus


class OrganizationResponse(UUIDSchema, TimestampSchema):
    name: str
    organization_type: OrganizationType
    registration_number: str | None = None
    email: str | None = None
    phone_number: str | None = None
    address: str | None = None
    city: str | None = None
    country: str
    status: OrganizationStatus
    is_active: bool
