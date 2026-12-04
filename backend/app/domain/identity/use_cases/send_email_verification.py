# Fichier : backend/app/domain/identity/use_cases/send_email_verification.py
# Description : GÃ©nÃ©ration et envoi du lien de vÃ©rification

from urllib.parse import urlencode

from sqlalchemy.orm import Session

from app.core.config import Settings, settings
from app.domain.identity.exceptions import AccountNotFoundError
from app.domain.identity.use_cases.generate_email_verification import (
    GenerateEmailVerification,
)
from app.services.email_service import EmailService
from app.services.user_service import UserService


class SendEmailVerification:
    """GÃ©nÃ¨re un jeton et envoie le lien de vÃ©rification."""

    def __init__(
        self,
        email_service: EmailService | None = None,
        app_settings: Settings | None = None,
    ) -> None:
        self.settings = app_settings or settings

        self.user_service = UserService()
        self.generator = GenerateEmailVerification()

        self.email_service = (
            email_service or EmailService(self.settings)
        )

    def execute(self, db: Session, user_id: str) -> None:
        """GÃ©nÃ¨re le jeton puis envoie le lien par e-mail."""

        user = self.user_service.get_by_id(db, user_id)

        if user is None:
            raise AccountNotFoundError("Compte introuvable.")

        # Le gÃ©nÃ©rateur enregistre le jeton avant l'envoi.
        raw_token = self.generator.execute(db, user_id)

        base_url = self.settings.frontend_base_url.rstrip("/")
        query = urlencode({"token": raw_token})

        verification_url = (
            f"{base_url}/verify-email?{query}"
        )

        self.email_service.send_verification_email(
            recipient=user.email,
            first_name=user.first_name,
            verification_url=verification_url,
        )
