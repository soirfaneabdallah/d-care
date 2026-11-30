
# ============================================================
# Fichier : backend/app/models/specialty.py
# Description : Modèles SQLAlchemy des spécialités médicales
# et de leurs associations avec les professionnels
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class SpecialtyVerificationStatus(str, enum.Enum):
    """États de vérification d'une spécialité professionnelle."""

    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class Specialty(Base):
    """Catalogue des spécialités médicales."""

    __tablename__ = "specialties"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class ProfessionalSpecialty(Base):
    """Association entre un professionnel et une spécialité."""

    __tablename__ = "professional_specialties"

    __table_args__ = (
        UniqueConstraint(
            "professional_id",
            "specialty_id",
            name="uq_professional_specialty",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    professional_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("professionals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    specialty_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("specialties.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    verification_status: Mapped[SpecialtyVerificationStatus] = (
        mapped_column(
            Enum(
                SpecialtyVerificationStatus,
                name="specialty_verification_status",
            ),
            default=SpecialtyVerificationStatus.PENDING,
            nullable=False,
        )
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
