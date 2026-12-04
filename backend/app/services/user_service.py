# Fichier : backend/app/services/user_service.py

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.base_service import BaseService


class UserService(BaseService[User]):
    """Gestion mÃ©tier des utilisateurs."""

    def __init__(self) -> None:
        super().__init__(UserRepository())

    def get_by_email(
        self,
        db: Session,
        email: str,
    ) -> User | None:
        return self.repository.get_by_email(db, email)

    def email_exists(
        self,
        db: Session,
        email: str,
    ) -> bool:
        return self.repository.email_exists(db, email)
    
    
    
    def get_by_id_for_update(
        self,
        db: Session,
        user_id: str,
    ) -> User | None:
        return self.repository.get_by_id_for_update(db, user_id)
