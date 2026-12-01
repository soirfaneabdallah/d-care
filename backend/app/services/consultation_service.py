# Fichier : backend/app/services/consultation_service.py

from sqlalchemy.orm import Session

from app.models.consultation import Consultation
from app.repositories.consultation_repository import ConsultationRepository
from app.services.base_service import BaseService


class ConsultationService(BaseService[Consultation]):
    """Gestion mÃ©tier des consultations."""

    def __init__(self) -> None:
        super().__init__(ConsultationRepository())

    def create_consultation(
        self,
        db: Session,
        obj_in: dict,
    ) -> Consultation:
        return self.create(db, obj_in)

    def get_consultation(
        self,
        db: Session,
        consultation_id: str,
    ) -> Consultation | None:
        return self.get_by_id(db, consultation_id)
