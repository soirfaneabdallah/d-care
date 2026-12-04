
# Fichier : backend/app/repositories/user_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Accès aux données des utilisateurs."""

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        statement = select(User).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement)

    def get_by_id_for_update(
        self,
        db: Session,
        user_id: str,
    ) -> User | None:
        """Récupère un utilisateur en verrouillant sa ligne."""

        statement = (
            select(User)
            .where(User.id == user_id)
            .with_for_update()
        )
        return db.scalar(statement)

    def email_exists(self, db: Session, email: str) -> bool:
        statement = select(User.id).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement) is not None
