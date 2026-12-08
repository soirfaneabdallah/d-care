
# Fichier : backend/app/schemas/professionals/professional.py

from datetime import datetime

from pydantic import Field, model_validator

from app.models import (
    ProfessionalStatus,
    ProfessionalType,
    SpecialtyVerificationStatus,
)
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


# ============================================================
# PROFIL PROFESSIONNEL
# ============================================================

class ProfessionalCreate(BaseSchema):
    user_id: str
    professional_number: str = Field(min_length=1, max_length=100)
    profession: ProfessionalType
    other_profession: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=255)
    issuing_authority: str | None = Field(default=None, max_length=200)


class ProfessionalUpdate(BaseSchema):
    """Schéma de mise à jour réservé aux opérations administratives."""

    professional_number: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )
    profession: ProfessionalType | None = None
    other_profession: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=255)
    issuing_authority: str | None = Field(default=None, max_length=200)


class ProfessionalProfileUpdate(BaseSchema):
    """Schéma utilisable par le professionnel pour son propre profil."""

    profession: ProfessionalType | None = None
    other_profession: str | None = Field(default=None, max_length=150)
    qualification: str | None = Field(default=None, max_length=255)
    issuing_authority: str | None = Field(default=None, max_length=200)

    @model_validator(mode="after")
    def validate_other_profession(self):
        if self.profession == ProfessionalType.OTHER:
            if not self.other_profession or not self.other_profession.strip():
                raise ValueError(
                    "Veuillez préciser votre profession."
                )

        if self.other_profession is not None:
            if not self.other_profession.strip():
                raise ValueError(
                    "La profession complémentaire ne peut pas être vide."
                )

        return self


class ProfessionalStatusUpdate(BaseSchema):
    verification_status: ProfessionalStatus


class ProfessionalResponse(UUIDSchema, TimestampSchema):
    user_id: str
    professional_number: str
    profession: ProfessionalType
    other_profession: str | None = None
    qualification: str | None = None
    issuing_authority: str | None = None
    verification_status: ProfessionalStatus
    verified_at: datetime | None = None


class ProfessionalDirectoryResponse(BaseSchema):
    """Informations non sensibles affichées dans l'annuaire."""

    id: str
    professional_number: str
    profession: ProfessionalType
    other_profession: str | None = None
    qualification: str | None = None
    first_name: str
    last_name: str


class ProfessionalVerificationStatusResponse(BaseSchema):
    professional_id: str
    verification_status: ProfessionalStatus
    verified_at: datetime | None = None


# ============================================================
# SPÉCIALITÉS
# ============================================================

class SpecialtyCreate(BaseSchema):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None


class SpecialtyResponse(UUIDSchema):
    code: str
    name: str
    description: str | None = None
    created_at: datetime


class ProfessionalSpecialtyCreate(BaseSchema):
    professional_id: str
    specialty_id: str


class ProfessionalSpecialtyStatusUpdate(BaseSchema):
    verification_status: SpecialtyVerificationStatus


class ProfessionalSpecialtyResponse(UUIDSchema):
    professional_id: str
    specialty_id: str
    verification_status: SpecialtyVerificationStatus
    verified_at: datetime | None = None
    created_at: datetime


class ProfessionalSpecialtyDetailResponse(BaseSchema):
    """Association enrichie avec les informations de la spécialité."""

    id: str
    professional_id: str
    specialty_id: str
    code: str
    name: str
    description: str | None = None
    verification_status: SpecialtyVerificationStatus
    verified_at: datetime | None = None
    created_at: datetime


class SpecialtyAssociationCreate(BaseSchema):
    """Données nécessaires pour associer une spécialité au profil."""

    specialty_id: str
