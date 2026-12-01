
# Fichier : backend/app/domain/identity/use_cases/register_user.py

"""Cas d'utilisation : création d'un compte utilisateur."""

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.domain.identity.exceptions import AccountAlreadyExistsError
from app.models.user import User, UserStatus
from app.services.user_service import UserService


class RegisterUser:
    """Crée un compte utilisateur en attente de validation."""

    def __init__(self) -> None:
        self.user_service = UserService()

    def execute(
        self,
        db: Session,
        *,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        phone_number: str | None = None,
    ) -> User:
        normalized_email = email.strip().lower()

        if self.user_service.email_exists(db, normalized_email):
            raise AccountAlreadyExistsError(
                "Un compte utilise déjà cette adresse e-mail."
            )

        password_hash = hash_password(password)

        user_data = {
            "email": normalized_email,
            "password_hash": password_hash,
            "first_name": first_name.strip(),
            "last_name": last_name.strip(),
            "phone_number": phone_number,
            "status": UserStatus.PENDING,
            "is_email_verified": False,
            "is_totp_enabled": False,
        }

        return self.user_service.create(
            db,
            obj_in=user_data,
        )
