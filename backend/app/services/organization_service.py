# Fichier : backend/app/services/organization_service.py

from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.repositories.organization_repository import OrganizationRepository
from app.services.base_service import BaseService


class OrganizationService(BaseService[Organization]):
    """Gestion mÃ©tier des Ã©tablissements de santÃ©."""

    def __init__(self) -> None:
        super().__init__(OrganizationRepository())

    def get_by_name(
        self,
        db: Session,
        name: str,
    ) -> list[Organization]:
        return self.repository.get_by_name(db, name)

    def get_by_registration_number(
        self,
        db: Session,
        registration_number: str,
    ) -> Organization | None:
        return self.repository.get_by_registration_number(
            db,
            registration_number,
        )

    def registration_number_exists(
        self,
        db: Session,
        registration_number: str,
    ) -> bool:
        return self.repository.registration_number_exists(
            db,
            registration_number,
        )
