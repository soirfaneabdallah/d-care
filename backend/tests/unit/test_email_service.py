# Fichier : backend/tests/unit/test_email_service.py
# Description : Tests unitaires du service d'envoi des e-mails

from unittest.mock import MagicMock

import pytest
from pydantic import SecretStr, ValidationError

from app.core.config import Settings
from app.services.email_service import (
    EmailConfigurationError,
    EmailService,
) 

def make_settings(**overrides):
    """Construit une configuration isolée pour les tests."""

    values = {
        "smtp_host": "smtp.example.com",
        "smtp_port": 587,
        "smtp_username": None,
        "smtp_password": None,
        "smtp_sender_email": "noreply@example.com",
        "smtp_sender_name": "D-CARE",
        "smtp_use_tls": True,
        "smtp_use_ssl": False,
        "frontend_base_url": "http://localhost:3000",
    }

    values.update(overrides)

    return Settings(_env_file=None, **values)


def make_smtp_mock():
    """Construit un faux serveur SMTP."""

    smtp = MagicMock()
    smtp.__enter__.return_value = smtp
    return smtp


def test_send_verification_email_with_starttls(monkeypatch):
    """VÃ©rifie l'envoi avec STARTTLS et authentification."""

    smtp = make_smtp_mock()
    smtp_factory = MagicMock(return_value=smtp)

    monkeypatch.setattr(
        "app.services.email_service.smtplib.SMTP",
        smtp_factory,
    )

    config = make_settings(
        smtp_username="sender@example.com",
        smtp_password=SecretStr("application-password"),
    )

    service = EmailService(config)

    service.send_verification_email(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url="http://localhost:3000/verify-email?token=abc",
    )

    smtp_factory.assert_called_once_with(
        "smtp.example.com",
        587,
        timeout=15,
    )

    smtp.ehlo.assert_called()
    smtp.starttls.assert_called_once()
    smtp.login.assert_called_once_with(
        "sender@example.com",
        "application-password",
    )
    smtp.send_message.assert_called_once()

    message = smtp.send_message.call_args.args[0]

    assert message["To"] == "patient@example.com"
    assert "D-CARE" in message["Subject"]
    assert message.get_content_type() == "multipart/alternative"


def test_send_verification_email_without_authentication(monkeypatch):
    """VÃ©rifie l'envoi sans authentification SMTP."""

    smtp = make_smtp_mock()

    monkeypatch.setattr(
        "app.services.email_service.smtplib.SMTP",
        MagicMock(return_value=smtp),
    )

    service = EmailService(make_settings())

    service.send_verification_email(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url="http://localhost:3000/verify-email?token=abc",
    )

    smtp.send_message.assert_called_once()
    smtp.login.assert_not_called()


def test_send_verification_email_with_ssl(monkeypatch):
    """VÃ©rifie l'utilisation de SMTP_SSL."""

    smtp = make_smtp_mock()
    smtp_ssl_factory = MagicMock(return_value=smtp)

    monkeypatch.setattr(
        "app.services.email_service.smtplib.SMTP_SSL",
        smtp_ssl_factory,
    )

    config = make_settings(
        smtp_port=465,
        smtp_use_tls=False,
        smtp_use_ssl=True,
    )

    service = EmailService(config)

    service.send_verification_email(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url="https://example.com/verify-email?token=abc",
    )

    smtp_ssl_factory.assert_called_once_with(
        "smtp.example.com",
        465,
        timeout=15,
    )

    smtp.starttls.assert_not_called()
    smtp.send_message.assert_called_once()


def test_missing_smtp_host():
    """Refuse l'envoi si le serveur SMTP est absent."""

    service = EmailService(
        make_settings(smtp_host=None)
    )

    with pytest.raises(
        EmailConfigurationError,
        match="SMTP_HOST",
    ):
        service.send_verification_email(
            recipient="patient@example.com",
            first_name="Ali",
            verification_url="http://example.com/verify",
        )


def test_missing_sender_email():
    """Refuse l'envoi si l'adresse expÃ©ditrice est absente."""

    service = EmailService(
        make_settings(smtp_sender_email=None)
    )

    with pytest.raises(
        EmailConfigurationError,
        match="SMTP_SENDER_EMAIL",
    ):
        service.send_verification_email(
            recipient="patient@example.com",
            first_name="Ali",
            verification_url="http://example.com/verify",
        )


def test_tls_and_ssl_cannot_be_enabled_together():
    """Refuse une configuration TLS et SSL simultanée."""

    with pytest.raises(
        ValidationError,
        match="SMTP_USE_TLS et SMTP_USE_SSL",
    ):
        make_settings(
            smtp_use_tls=True,
            smtp_use_ssl=True,
        )


def test_smtp_credentials_must_be_provided_together():
    """Refuse une configuration avec un seul identifiant."""

    service = EmailService(
        make_settings(
            smtp_username="sender@example.com",
            smtp_password=None,
        )
    )

    with pytest.raises(
        EmailConfigurationError,
        match="fournis ensemble",
    ):
        service.send_verification_email(
            recipient="patient@example.com",
            first_name="Ali",
            verification_url="http://example.com/verify",
        )


def test_email_contains_html_and_text_alternatives(monkeypatch):
    """VÃ©rifie la prÃ©sence des versions texte et HTML."""

    smtp = make_smtp_mock()

    monkeypatch.setattr(
        "app.services.email_service.smtplib.SMTP",
        MagicMock(return_value=smtp),
    )

    service = EmailService(make_settings())

    service.send_verification_email(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url="http://example.com/verify?token=xyz",
    )

    message = smtp.send_message.call_args.args[0]

    assert message.is_multipart()
    assert len(message.get_payload()) == 2

    content_types = {
        part.get_content_type()
        for part in message.get_payload()
    }

    assert content_types == {
        "text/plain",
        "text/html",
    }
