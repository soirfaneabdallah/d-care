# Fichier : backend/app/repositories/consultation_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Consultation
from app.repositories.base import BaseRepository


class ConsultationRepository(BaseRepository[Consultation]):

    def __init__(self) -> None:
        super().__init__(Consultation)

    def get_by_appointment(
        self,
        db: Session,
        appointment_id: str,
    ) -> Consultation | None:
        statement = select(Consultation).where(
            Consultation.appointment_id == appointment_id
        )
        return db.scalar(statement)

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Consultation]:
        statement = (
            select(Consultation)
            .where(Consultation.patient_id == patient_id)
            .order_by(Consultation.started_at.desc())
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
    ) -> list[Consultation]:
        statement = (
            select(Consultation)
            .where(Consultation.professional_id == professional_id)
            .order_by(Consultation.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())
