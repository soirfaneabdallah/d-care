
# ============================================================
# Fichier : backend/app/models/professional.py
# Description : Modèle SQLAlchemy des professionnels de santé
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ProfessionalType(str, enum.Enum):
    """Professions représentées dans D-CARE."""

    GENERAL_PRACTITIONER = "general_practitioner"
    SPECIALIST_PHYSICIAN = "specialist_physician"
    NURSE = "nurse"
    MIDWIFE = "midwife"
    LABORATORY_TECHNICIAN = "laboratory_technician"
    PHARMACIST = "pharmacist"
    PHYSIOTHERAPIST = "physiotherapist"
    PSYCHOLOGIST = "psychologist"
    RADIOLOGY_TECHNICIAN = "radiology_technician"
    NUTRITIONIST = "nutritionist"
    DENTIST = "dentist"
    OTHER = "other"


class ProfessionalStatus(str, enum.Enum):
    """États possibles d'un profil professionnel."""

    PENDING_VERIFICATION = "pending_verification"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DISABLED = "disabled"


class Professional(Base):
    """Profil professionnel indépendant du compte utilisateur."""

    __tablename__ = "professionals"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False,
        index=True,
    )

    professional_number: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    profession: Mapped[ProfessionalType] = mapped_column(
        Enum(ProfessionalType, name="professional_type"),
        nullable=False,
    )

    other_profession: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    qualification: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    issuing_authority: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    verification_status: Mapped[ProfessionalStatus] = mapped_column(
        Enum(ProfessionalStatus, name="professional_status"),
        default=ProfessionalStatus.PENDING_VERIFICATION,
        nullable=False,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship()
