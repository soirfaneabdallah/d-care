
# Fichier : backend/app/domain/identity/use_cases/verify_email.py

import hashlib

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    ExpiredEmailVerificationTokenError,
    InvalidEmailVerificationTokenError,
)
from app.repositories.email_verification_token_repository import (
    EmailVerificationTokenRepository,
)
from app.services.user_service import UserService


class VerifyEmail:
    """Vérifie une adresse e-mail à partir d'un jeton à usage unique."""

    def __init__(self) -> None:
        self.user_service = UserService()
        self.token_repository = EmailVerificationTokenRepository()

    def execute(self, db: Session, raw_token: str):
        """Vérifie et consomme atomiquement un jeton."""

        if not raw_token or not raw_token.strip():
            raise InvalidEmailVerificationTokenError(
                "Jeton de vérification invalide."
            )

        token_hash = hashlib.sha256(
            raw_token.encode("utf-8")
        ).hexdigest()

        try:
            verification_token = self.token_repository.get_by_hash(
                db,
                token_hash,
            )

            if verification_token is None:
                raise InvalidEmailVerificationTokenError(
                    "Jeton de vérification invalide."
                )

            if (
                verification_token.used_at is not None
                or verification_token.revoked_at is not None
            ):
                raise InvalidEmailVerificationTokenError(
                    "Ce jeton a déjà été utilisé ou révoqué."
                )

            now = datetime.now(timezone.utc)
            expires_at = verification_token.expires_at

            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(
                    tzinfo=timezone.utc
                )

            if expires_at <= now:
                raise ExpiredEmailVerificationTokenError(
                    "Le jeton de vérification a expiré."
                )

            user = self.user_service.get_by_id(
                db,
                verification_token.user_id,
            )

            if user is None:
                raise AccountNotFoundError("Compte introuvable.")

            if user.is_email_verified:
                raise InvalidEmailVerificationTokenError(
                    "Cette adresse e-mail est déjà vérifiée."
                )

            consumed = self.token_repository.consume_if_active(
                db,
                verification_token.id,
                now,
            )

            if not consumed:
                raise InvalidEmailVerificationTokenError(
                    "Ce jeton a déjà été utilisé ou révoqué."
                )

            user.is_email_verified = True

            db.commit()
            db.refresh(user)

            return user

        except Exception:
            db.rollback()
            raise
