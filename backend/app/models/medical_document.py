
# ============================================================
# Fichier : backend/app/models/medical_document.py
# Description : Modèle des documents médicaux des patients
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MedicalDocumentType(str, enum.Enum):
    """Catégories de documents médicaux."""

    LABORATORY_RESULT = "laboratory_result"
    IMAGING = "imaging"
    PRESCRIPTION = "prescription"
    MEDICAL_REPORT = "medical_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    MEDICAL_CERTIFICATE = "medical_certificate"
    OTHER = "other"


class MedicalDocumentStatus(str, enum.Enum):
    """États d'un document médical."""

    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class MedicalDocument(Base):
    """Document médical associé à un dossier patient."""

    __tablename__ = "medical_documents"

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

    document_type: Mapped[MedicalDocumentType] = mapped_column(
        Enum(MedicalDocumentType, name="medical_document_type"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    storage_key: Mapped[str] = mapped_column(
        String(500),
        unique=True,
        nullable=False,
    )

    mime_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    file_size_bytes: Mapped[int] = mapped_column(
        nullable=False,
    )

    status: Mapped[MedicalDocumentStatus] = mapped_column(
        Enum(MedicalDocumentStatus, name="medical_document_status"),
        default=MedicalDocumentStatus.ACTIVE,
        nullable=False,
    )

    uploaded_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    uploaded_at: Mapped[datetime] = mapped_column(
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
