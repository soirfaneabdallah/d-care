
# Fichier : backend/create_send_email_verification_tests.ps1
# Description : Création des tests unitaires de SendEmailVerification

Set-Location -LiteralPath $PSScriptRoot

$testFile = Join-Path $PSScriptRoot "tests\unit\test_send_email_verification.py"

$testContent = @'
# Fichier : backend/tests/unit/test_send_email_verification.py
# Description : Tests unitaires du cas d'utilisation d'envoi de vérification

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.config import Settings
from app.domain.identity.exceptions import AccountNotFoundError
from app.domain.identity.use_cases import send_email_verification as module


def make_settings(frontend_base_url="http://localhost:3000"):
    """Construit une configuration isolée pour les tests."""

    return Settings(
        _env_file=None,
        frontend_base_url=frontend_base_url,
    )


def make_user():
    """Construit un utilisateur fictif."""

    return SimpleNamespace(
        id="user-123",
        email="patient@example.com",
        first_name="Ali",
    )


def test_missing_user_raises_account_not_found(monkeypatch):
    """Un compte inexistant ne doit pas générer ni envoyer de jeton."""

    user_service = MagicMock()
    user_service.get_by_id.return_value = None

    generator = MagicMock()
    email_service = MagicMock()

    monkeypatch.setattr(module, "UserService", lambda: user_service)
    monkeypatch.setattr(
        module,
        "GenerateEmailVerification",
        lambda: generator,
    )

    use_case = module.SendEmailVerification(
        email_service=email_service,
        app_settings=make_settings(),
    )

    db = MagicMock()

    with pytest.raises(AccountNotFoundError):
        use_case.execute(db, "user-inexistant")

    user_service.get_by_id.assert_called_once_with(
        db,
        "user-inexistant",
    )
    generator.execute.assert_not_called()
    email_service.send_verification_email.assert_not_called()


def test_success_generates_token_before_sending_email(monkeypatch):
    """Le jeton doit être généré avant l'envoi de l'e-mail."""

    events = []

    user_service = MagicMock()
    user_service.get_by_id.return_value = make_user()

    generator = MagicMock()

    def generate_token(db, user_id):
        events.append("generation")
        return "token-test"

    generator.execute.side_effect = generate_token

    email_service = MagicMock()

    def send_email(**kwargs):
        events.append("envoi")

    email_service.send_verification_email.side_effect = send_email

    monkeypatch.setattr(module, "UserService", lambda: user_service)
    monkeypatch.setattr(
        module,
        "GenerateEmailVerification",
        lambda: generator,
    )

    db = MagicMock()

    use_case = module.SendEmailVerification(
        email_service=email_service,
        app_settings=make_settings("http://localhost:3000/"),
    )

    use_case.execute(db, "user-123")

    assert events == ["generation", "envoi"]

    generator.execute.assert_called_once_with(db, "user-123")

    email_service.send_verification_email.assert_called_once_with(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url=(
            "http://localhost:3000/verify-email?token=token-test"
        ),
    )


def test_verification_token_is_url_encoded(monkeypatch):
    """Les caractères spéciaux du jeton doivent être encodés dans l'URL."""

    user_service = MagicMock()
    user_service.get_by_id.return_value = make_user()

    generator = MagicMock()
    generator.execute.return_value = "abc+/="

    email_service = MagicMock()

    monkeypatch.setattr(module, "UserService", lambda: user_service)
    monkeypatch.setattr(
        module,
        "GenerateEmailVerification",
        lambda: generator,
    )

    use_case = module.SendEmailVerification(
        email_service=email_service,
        app_settings=make_settings(),
    )

    use_case.execute(MagicMock(), "user-123")

    email_service.send_verification_email.assert_called_once_with(
        recipient="patient@example.com",
        first_name="Ali",
        verification_url=(
            "http://localhost:3000/verify-email?token=abc%2B%2F%3D"
        ),
    )


def test_email_error_is_propagated_after_token_generation(monkeypatch):
    """Une erreur d'envoi ne doit pas masquer l'erreur SMTP."""

    user_service = MagicMock()
    user_service.get_by_id.return_value = make_user()

    generator = MagicMock()
    generator.execute.return_value = "token-test"

    email_service = MagicMock()
    email_service.send_verification_email.side_effect = (
        RuntimeError("Erreur SMTP")
    )

    monkeypatch.setattr(module, "UserService", lambda: user_service)
    monkeypatch.setattr(
        module,
        "GenerateEmailVerification",
        lambda: generator,
    )

    use_case = module.SendEmailVerification(
        email_service=email_service,
        app_settings=make_settings(),
    )

    with pytest.raises(RuntimeError, match="Erreur SMTP"):
        use_case.execute(MagicMock(), "user-123")

    generator.execute.assert_called_once()
    email_service.send_verification_email.assert_called_once()
'@

$directory = Split-Path -Parent $testFile

if (-not (Test-Path $directory)) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}

Set-Content -Path $testFile -Value $testContent -Encoding UTF8

Write-Host "Fichier de tests créé : $testFile" -ForegroundColor Green
