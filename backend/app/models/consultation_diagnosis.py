
# ============================================================
# Fichier : backend/app/models/consultation_diagnosis.py
# Description : Diagnostics établis pendant une consultation
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ConsultationDiagnosisType(str, enum.Enum):
    """Nature du diagnostic."""

    PRIMARY = "primary"
    SECONDARY = "secondary"
    DIFFERENTIAL = "differential"


class ConsultationDiagnosis(Base):
    """Diagnostic associé à une consultation médicale."""

    __tablename__ = "consultation_diagnoses"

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

    diagnosis_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    diagnosis_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
    )

    diagnosis_type: Mapped[ConsultationDiagnosisType] = mapped_column(
        Enum(
            ConsultationDiagnosisType,
            name="consultation_diagnosis_type",
        ),
        default=ConsultationDiagnosisType.PRIMARY,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    diagnosed_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    diagnosed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
