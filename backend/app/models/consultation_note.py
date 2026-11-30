
# ============================================================
# Fichier : backend/app/models/consultation_note.py
# Description : Notes cliniques associées aux consultations
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ConsultationNoteType(str, enum.Enum):
    """Types de notes cliniques."""

    CHIEF_COMPLAINT = "chief_complaint"
    MEDICAL_HISTORY = "medical_history"
    CLINICAL_EXAMINATION = "clinical_examination"
    ASSESSMENT = "assessment"
    TREATMENT_PLAN = "treatment_plan"
    FOLLOW_UP = "follow_up"
    OTHER = "other"


class ConsultationNoteStatus(str, enum.Enum):
    """États d'une note clinique."""

    DRAFT = "draft"
    SIGNED = "signed"
    AMENDED = "amended"


class ConsultationNote(Base):
    """Note clinique rédigée pendant une consultation."""

    __tablename__ = "consultation_notes"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    consultation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("consultations.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    note_type: Mapped[ConsultationNoteType] = mapped_column(
        Enum(
            ConsultationNoteType,
            name="consultation_note_type",
        ),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[ConsultationNoteStatus] = mapped_column(
        Enum(
            ConsultationNoteStatus,
            name="consultation_note_status",
        ),
        default=ConsultationNoteStatus.DRAFT,
        nullable=False,
    )

    created_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    signed_at: Mapped[datetime | None] = mapped_column(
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
