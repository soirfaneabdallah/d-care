# Fichier : backend/app/services/professional_service.py

from sqlalchemy.orm import Session

from app.models.professional import Professional
from app.repositories.professional_repository import ProfessionalRepository
from app.services.base_service import BaseService


class ProfessionalService(BaseService[Professional]):
    """Gestion mÃ©tier des professionnels de santÃ©."""

    def __init__(self) -> None:
        super().__init__(ProfessionalRepository())

    def get_by_user_id(
        self,
        db: Session,
        user_id: str,
    ) -> Professional | None:
        return self.repository.get_by_user_id(db, user_id)

    def get_by_professional_number(
        self,
        db: Session,
        professional_number: str,
    ) -> Professional | None:
        return self.repository.get_by_professional_number(
            db,
            professional_number,
        )

    def professional_number_exists(
        self,
        db: Session,
        professional_number: str,
    ) -> bool:
        return self.repository.professional_number_exists(
            db,
            professional_number,
        )
