
# ============================================================
# Fichier : backend/app/models/patient_account.py
# Description : Association entre les patients et les comptes
# utilisateurs, y compris les représentants légaux
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PatientAccountRelationship(str, enum.Enum):
    """Nature du lien entre le compte et le patient."""

    SELF = "self"
    LEGAL_REPRESENTATIVE = "legal_representative"
    AUTHORIZED_REPRESENTATIVE = "authorized_representative"
    GUARDIAN = "guardian"


class PatientAccountStatus(str, enum.Enum):
    """États possibles de l'association."""

    PENDING = "pending"
    VERIFIED = "verified"
    REVOKED = "revoked"


class PatientAccount(Base):
    """Association vérifiable entre un patient et un compte."""

    __tablename__ = "patient_accounts"

    __table_args__ = (
        UniqueConstraint(
            "patient_id",
            "user_id",
            name="uq_patient_user_account",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    patient_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("patients.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    relationship_type: Mapped[PatientAccountRelationship] = mapped_column(
        Enum(
            PatientAccountRelationship,
            name="patient_account_relationship",
        ),
        nullable=False,
    )

    status: Mapped[PatientAccountStatus] = mapped_column(
        Enum(
            PatientAccountStatus,
            name="patient_account_status",
        ),
        default=PatientAccountStatus.PENDING,
        nullable=False,
    )

    verified_by_user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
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
