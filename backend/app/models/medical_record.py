
# ============================================================
# Fichier : backend/app/models/medical_record.py
# Description : Modèle SQLAlchemy du dossier médical global
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MedicalRecordStatus(str, enum.Enum):
    """États possibles d'un dossier médical."""

    ACTIVE = "active"
    ARCHIVED = "archived"
    CLOSED = "closed"


class MedicalRecord(Base):
    """Dossier médical global d'un patient."""

    __tablename__ = "medical_records"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    patient_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("patients.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False,
        index=True,
    )

    record_number: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    status: Mapped[MedicalRecordStatus] = mapped_column(
        Enum(MedicalRecordStatus, name="medical_record_status"),
        default=MedicalRecordStatus.ACTIVE,
        nullable=False,
    )

    opened_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    opened_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    closed_at: Mapped[datetime | None] = mapped_column(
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
