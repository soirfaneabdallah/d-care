# Fichier : backend/app/repositories/appointment_repository.py

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment
from app.repositories.base import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):

    def __init__(self) -> None:
        super().__init__(Appointment)

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.patient_id == patient_id)
            .order_by(Appointment.scheduled_start.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    def get_by_professional(
        self,
        db: Session,
        professional_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.professional_id == professional_id)
            .order_by(Appointment.scheduled_start.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    def get_between_dates(
        self,
        db: Session,
        start: datetime,
        end: datetime,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(
                Appointment.scheduled_start >= start,
                Appointment.scheduled_start < end,
            )
            .order_by(Appointment.scheduled_start.asc())
        )
        return list(db.scalars(statement).all())

    def get_by_status(
        self,
        db: Session,
        status,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.status == status)
            .order_by(Appointment.scheduled_start.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())
