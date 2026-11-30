
# ============================================================
# Fichier : backend/app/models/care_relationship.py
# Description : Relations de prise en charge entre patients,
# professionnels et établissements de santé
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CareRelationshipType(str, enum.Enum):
    """Types de relations de soin."""

    CONSULTATION = "consultation"
    TREATMENT = "treatment"
    FOLLOW_UP = "follow_up"
    HOSPITALIZATION = "hospitalization"
    HOME_CARE = "home_care"
    OTHER = "other"


class CareRelationshipStatus(str, enum.Enum):
    """États possibles d'une relation de soin."""

    PENDING = "pending"
    ACTIVE = "active"
    ENDED = "ended"
    REVOKED = "revoked"


class CareRelationship(Base):
    """Relation de prise en charge d'un patient par un professionnel."""

    __tablename__ = "care_relationships"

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

    professional_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("professionals.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    organization_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    relationship_type: Mapped[CareRelationshipType] = mapped_column(
        Enum(
            CareRelationshipType,
            name="care_relationship_type",
        ),
        nullable=False,
    )

    status: Mapped[CareRelationshipStatus] = mapped_column(
        Enum(
            CareRelationshipStatus,
            name="care_relationship_status",
        ),
        default=CareRelationshipStatus.PENDING,
        nullable=False,
    )

    starts_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    ends_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    authorized_by_user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    authorized_at: Mapped[datetime | None] = mapped_column(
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
