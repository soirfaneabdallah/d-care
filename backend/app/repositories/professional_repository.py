# Fichier : backend/app/repositories/professional_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Professional
from app.repositories.base import BaseRepository


class ProfessionalRepository(BaseRepository[Professional]):

    def __init__(self) -> None:
        super().__init__(Professional)

    def get_by_user_id(
        self,
        db: Session,
        user_id: str,
    ) -> Professional | None:
        statement = select(Professional).where(
            Professional.user_id == user_id
        )
        return db.scalar(statement)

    def get_by_professional_number(
        self,
        db: Session,
        professional_number: str,
    ) -> Professional | None:
        statement = select(Professional).where(
            Professional.professional_number == professional_number
        )
        return db.scalar(statement)

    def professional_number_exists(
        self,
        db: Session,
        professional_number: str,
    ) -> bool:
        statement = select(Professional.id).where(
            Professional.professional_number == professional_number
        )
        return db.scalar(statement) is not None

    def get_by_verification_status(
        self,
        db: Session,
        verification_status,
    ) -> list[Professional]:
        statement = select(Professional).where(
            Professional.verification_status == verification_status
        )
        return list(db.scalars(statement).all())
