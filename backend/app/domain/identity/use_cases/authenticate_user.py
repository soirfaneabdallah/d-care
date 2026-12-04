# Fichier : backend/app/domain/identity/use_cases/authenticate_user.py

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.domain.identity.exceptions import (
    AccountLockedError,
    AccountNotActiveError,
    EmailNotVerifiedError,
    InvalidCredentialsError,
)
from app.domain.identity.use_cases.manage_refresh_token_session import (
    ManageRefreshTokenSession,
)
from app.models import UserStatus
from app.services.user_service import UserService


class AuthenticateUser:
    def __init__(self):
        self.user_service = UserService()
        self.session_manager = ManageRefreshTokenSession()

    @staticmethod
    def _normalize_datetime(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    def _check_lock(self, db: Session, user):
        if user.locked_until is None:
            return

        now = self._now()
        locked_until = self._normalize_datetime(user.locked_until)

        if locked_until > now:
            raise AccountLockedError(
                "Compte temporairement verrouillÃ©. RÃ©essayez ultÃ©rieurement."
            )

        user.failed_login_attempts = 0
        user.locked_until = None
        db.commit()

    def _register_failed_attempt(self, db: Session, user):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1

        maximum = settings.max_failed_login_attempts

        if user.failed_login_attempts >= maximum:
            user.locked_until = (
                self._now()
                + __import__("datetime").timedelta(
                    minutes=settings.login_lockout_minutes
                )
            )
            db.commit()
            raise AccountLockedError(
                "Trop de tentatives Ã©chouÃ©es. Votre compte est temporairement verrouillÃ©."
            )

        db.commit()

    def execute(self, db: Session, *, email: str, password: str):
        normalized_email = email.strip().lower()
        user = self.user_service.get_by_email(db, normalized_email)

        # Ne pas rÃ©vÃ©ler si une adresse email existe.
        if user is None or user.password_hash is None:
            raise InvalidCredentialsError("Identifiants invalides.")

        self._check_lock(db, user)

        if not verify_password(password, user.password_hash):
            self._register_failed_attempt(db, user)
            raise InvalidCredentialsError("Identifiants invalides.")

        if not user.is_email_verified:
            raise EmailNotVerifiedError(
                "Veuillez vÃ©rifier votre adresse email avant de vous connecter."
            )

        if user.status != UserStatus.ACTIVE:
            raise AccountNotActiveError("Ce compte n'est pas actif.")

        # Une authentification rÃ©ussie remet le compteur Ã  zÃ©ro.
        user.failed_login_attempts = 0
        user.locked_until = None
        db.commit()

        access_token = create_access_token(subject=user.id)
        refresh_token = self.session_manager.create_session(db, user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
