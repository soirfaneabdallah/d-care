
# ============================================================
# Fichier : backend/app/models/medical_history.py
# Description : Modèle des antécédents médicaux du patient
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MedicalHistoryType(str, enum.Enum):
    """Catégories d'antécédents médicaux."""

    MEDICAL = "medical"
    SURGICAL = "surgical"
    FAMILY = "family"
    SOCIAL = "social"


class MedicalHistory(Base):
    """Antécédent médical associé à un dossier médical."""

    __tablename__ = "medical_histories"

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

    history_type: Mapped[MedicalHistoryType] = mapped_column(
        Enum(MedicalHistoryType, name="medical_history_type"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    onset_date: Mapped[datetime | None] = mapped_column(
        Date,
        nullable=True,
    )

    resolved_date: Mapped[datetime | None] = mapped_column(
        Date,
        nullable=True,
    )

    recorded_by_user_id: Mapped[str] = mapped_column(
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
