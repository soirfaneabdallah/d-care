
# ============================================================
# Fichier : backend/app/models/care_plan_item.py
# Description : Actions individuelles d'un plan de soins
# ============================================================

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CarePlanItemType(str, enum.Enum):
    """Catégories d'actions d'un plan de soins."""

    MEDICAL_EXAM = "medical_exam"
    FOLLOW_UP = "follow_up"
    TREATMENT = "treatment"
    PROCEDURE = "procedure"
    REHABILITATION = "rehabilitation"
    EDUCATION = "education"
    OTHER = "other"


class CarePlanItemStatus(str, enum.Enum):
    """États d'une action du plan de soins."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    OVERDUE = "overdue"


class CarePlanItem(Base):
    """Action individuelle associée à un plan de soins."""

    __tablename__ = "care_plan_items"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    care_plan_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("care_plans.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    item_type: Mapped[CarePlanItemType] = mapped_column(
        Enum(CarePlanItemType, name="care_plan_item_type"),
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

    status: Mapped[CarePlanItemStatus] = mapped_column(
        Enum(CarePlanItemStatus, name="care_plan_item_status"),
        default=CarePlanItemStatus.PENDING,
        nullable=False,
    )

    scheduled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    assigned_to_user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    completed_by_user_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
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

