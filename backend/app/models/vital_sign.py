
# ============================================================
# Fichier : backend/app/models/vital_sign.py
# Description : Modèle des constantes vitales des patients
# ============================================================

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class VitalSign(Base):
    """Mesures des constantes vitales d'un patient."""

    __tablename__ = "vital_signs"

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

    temperature_celsius: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True,
    )

    systolic_blood_pressure: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    diastolic_blood_pressure: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    heart_rate: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    respiratory_rate: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    oxygen_saturation: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 1),
        nullable=True,
    )

    weight_kg: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    height_cm: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    blood_glucose: Mapped[Decimal | None] = mapped_column(
        Numeric(6, 2),
        nullable=True,
    )

    blood_glucose_unit: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    measured_by_user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
