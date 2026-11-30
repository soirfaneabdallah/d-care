
# ============================================================
# Fichier : backend/app/models/prescription_item.py
# Description : Lignes de médicaments d'une prescription
# ============================================================

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PrescriptionItem(Base):
    """Médicament ou produit figurant sur une prescription."""

    __tablename__ = "prescription_items"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    prescription_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("medical_prescriptions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    medication_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    active_ingredient: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    pharmaceutical_form: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    dosage: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    route: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    frequency: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    duration_days: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    quantity: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    instructions: Mapped[str | None] = mapped_column(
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
