# Fichier : backend/app/domain/identity/use_cases/generate_email_verification.py

import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    EmailAlreadyVerifiedError,
)
from app.models.email_verification_token import EmailVerificationToken
from app.repositories.email_verification_token_repository import (
    EmailVerificationTokenRepository,
)
from app.services.user_service import UserService


class GenerateEmailVerification:
    """GÃ©nÃ¨re un jeton de vÃ©rification d'adresse e-mail."""

    def __init__(self) -> None:
        self.user_service = UserService()
        self.token_repository = EmailVerificationTokenRepository()

    def execute(
        self,
        db: Session,
        user_id: str,
        *,
        expires_in_minutes: int = 30,
    ) -> str:
        if expires_in_minutes <= 0:
            raise ValueError("La durÃ©e de validitÃ© doit Ãªtre positive.")

        user = self.user_service.get_by_id_for_update(db, user_id)

        if user is None:
            raise AccountNotFoundError("Compte introuvable.")

        if user.is_email_verified:
            raise EmailAlreadyVerifiedError(
                "Cette adresse e-mail est dÃ©jÃ  vÃ©rifiÃ©e."
            )

        now = datetime.now(timezone.utc)

        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(
            raw_token.encode("utf-8")
        ).hexdigest()

        self.token_repository.revoke_active_for_user(
            db,
            user.id,
            now,
        )

        verification_token = EmailVerificationToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=now + timedelta(minutes=expires_in_minutes),
        )

        self.token_repository.add(db, verification_token)

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        return raw_token
