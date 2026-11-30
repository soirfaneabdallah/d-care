
# ============================================================
# Fichier : backend/app/models/medical_allergy.py
# Description : Modèle des allergies et réactions du patient
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AllergySeverity(str, enum.Enum):
    """Niveaux de gravité d'une réaction allergique."""

    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    LIFE_THREATENING = "life_threatening"
    UNKNOWN = "unknown"


class MedicalAllergyStatus(str, enum.Enum):
    """États d'une allergie enregistrée."""

    ACTIVE = "active"
    RESOLVED = "resolved"
    UNCONFIRMED = "unconfirmed"


class MedicalAllergy(Base):
    """Allergie ou réaction connue associée à un dossier médical."""

    __tablename__ = "medical_allergies"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    medical_record_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("medical_records.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    substance: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    reaction: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    severity: Mapped[AllergySeverity] = mapped_column(
        Enum(AllergySeverity, name="allergy_severity"),
        default=AllergySeverity.UNKNOWN,
        nullable=False,
    )

    status: Mapped[MedicalAllergyStatus] = mapped_column(
        Enum(MedicalAllergyStatus, name="medical_allergy_status"),
        default=MedicalAllergyStatus.ACTIVE,
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    recorded_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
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
