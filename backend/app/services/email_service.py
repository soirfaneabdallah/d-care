# Fichier : backend/app/services/email_service.py
# Description : Service d'envoi des e-mails D-CARE

import smtplib
from email.message import EmailMessage
from email.utils import formataddr

from app.core.config import Settings, settings
from app.services.email_templates import (
    email_verification_html,
    email_verification_text,
)


class EmailConfigurationError(Exception):
    """Configuration SMTP absente ou incorrecte."""


class EmailService:
    """Service responsable de l'envoi des e-mails."""

    def __init__(
        self,
        app_settings: Settings | None = None,
    ) -> None:
        self.settings = app_settings or settings

    def send_verification_email(
        self,
        *,
        recipient: str,
        first_name: str,
        verification_url: str,
    ) -> None:
        """Envoie un e-mail de vÃ©rification d'adresse."""

        config = self.settings

        if not config.smtp_host:
            raise EmailConfigurationError(
                "SMTP_HOST n'est pas configurÃ©."
            )

        if not config.smtp_sender_email:
            raise EmailConfigurationError(
                "SMTP_SENDER_EMAIL n'est pas configurÃ©."
            )

        if config.smtp_use_tls and config.smtp_use_ssl:
            raise EmailConfigurationError(
                "SMTP_USE_TLS et SMTP_USE_SSL ne peuvent pas "
                "Ãªtre activÃ©s simultanÃ©ment."
            )

        username = config.smtp_username
        password = config.smtp_password

        if bool(username) != bool(password):
            raise EmailConfigurationError(
                "Les identifiants SMTP doivent Ãªtre fournis ensemble."
            )

        message = EmailMessage()
        message["Subject"] = (
            "VÃ©rification de votre adresse e-mail - D-CARE"
        )
        message["From"] = formataddr(
            (config.smtp_sender_name, config.smtp_sender_email)
        )
        message["To"] = recipient

        message.set_content(
            email_verification_text(first_name, verification_url)
        )

        message.add_alternative(
            email_verification_html(first_name, verification_url),
            subtype="html",
        )

        if config.smtp_use_ssl:
            with smtplib.SMTP_SSL(
                config.smtp_host,
                config.smtp_port,
                timeout=15,
            ) as smtp:
                self._authenticate(smtp)
                smtp.send_message(message)
        else:
            with smtplib.SMTP(
                config.smtp_host,
                config.smtp_port,
                timeout=15,
            ) as smtp:
                smtp.ehlo()

                if config.smtp_use_tls:
                    smtp.starttls()
                    smtp.ehlo()

                self._authenticate(smtp)
                smtp.send_message(message)

    def _authenticate(self, smtp) -> None:
        """Authentifie la connexion SMTP si nÃ©cessaire."""

        username = self.settings.smtp_username
        password = self.settings.smtp_password

        if username and password:
            smtp.login(
                username,
                password.get_secret_value(),
            )
