
# ============================================================
# Fichier : backend/app/models/medical_condition.py
# Description : Modèle des maladies et affections diagnostiquées
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MedicalConditionStatus(str, enum.Enum):
    """États possibles d'une maladie ou affection."""

    ACTIVE = "active"
    RESOLVED = "resolved"
    INACTIVE = "inactive"
    IN_REMISSION = "in_remission"


class MedicalConditionSeverity(str, enum.Enum):
    """Niveaux de gravité d'une affection."""

    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class MedicalCondition(Base):
    """Maladie ou affection diagnostiquée chez un patient."""

    __tablename__ = "medical_conditions"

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

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
    )

    code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[MedicalConditionStatus] = mapped_column(
        Enum(
            MedicalConditionStatus,
            name="medical_condition_status",
        ),
        default=MedicalConditionStatus.ACTIVE,
        nullable=False,
    )

    severity: Mapped[MedicalConditionSeverity] = mapped_column(
        Enum(
            MedicalConditionSeverity,
            name="medical_condition_severity",
        ),
        default=MedicalConditionSeverity.UNKNOWN,
        nullable=False,
    )

    diagnosed_at: Mapped[datetime | None] = mapped_column(
        Date,
        nullable=True,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        Date,
        nullable=True,
    )

    diagnosed_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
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
