
# ============================================================
# Fichier : backend/app/models/medical_referral.py
# Description : Modèle des orientations médicales des patients
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MedicalReferralStatus(str, enum.Enum):
    """États possibles d'une orientation médicale."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class MedicalReferral(Base):
    """Orientation d'un patient vers un professionnel ou établissement."""

    __tablename__ = "medical_referrals"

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

    consultation_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("consultations.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    referring_professional_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("professionals.id", ondelete="RESTRICT"),
        nullable=False,
    )

    target_professional_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("professionals.id", ondelete="RESTRICT"),
        nullable=True,
    )

    target_organization_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=True,
    )

    reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    clinical_information: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[MedicalReferralStatus] = mapped_column(
        Enum(
            MedicalReferralStatus,
            name="medical_referral_status",
        ),
        default=MedicalReferralStatus.PENDING,
        nullable=False,
    )

    referred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    responded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    response_notes: Mapped[str | None] = mapped_column(
        Text,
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
