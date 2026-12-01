# Fichier : backend/app/repositories/user_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        statement = select(User).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement)

    def email_exists(self, db: Session, email: str) -> bool:
        statement = select(User.id).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement) is not None
