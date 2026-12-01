
# Fichier : scripts/create_identity_domain.ps1

$ErrorActionPreference = "Stop"

$directory = "backend\app\domain\identity"

New-Item -ItemType Directory -Path $directory -Force | Out-Null

$files = @{
    "__init__.py" = @'
# Fichier : backend/app/domain/identity/__init__.py

"""Domaine métier de gestion des identités."""
'@

    "exceptions.py" = @'
# Fichier : backend/app/domain/identity/exceptions.py

"""Exceptions métier du domaine Identity."""


class IdentityDomainError(Exception):
    """Exception de base du domaine Identity."""


class AccountAlreadyExistsError(IdentityDomainError):
    """Un compte avec cette identité existe déjà."""


class AccountNotFoundError(IdentityDomainError):
    """Le compte demandé est introuvable."""


class AccountNotActiveError(IdentityDomainError):
    """Le compte ne peut pas effectuer cette opération."""


class EmailNotVerifiedError(IdentityDomainError):
    """L'adresse e-mail du compte n'est pas vérifiée."""


class InvalidCredentialsError(IdentityDomainError):
    """Les identifiants fournis sont invalides."""


class PasswordPolicyError(IdentityDomainError):
    """Le mot de passe ne respecte pas les règles de sécurité."""
'@

    "policies.py" = @'
# Fichier : backend/app/domain/identity/policies.py

"""Règles métier relatives aux comptes utilisateurs."""

from app.models.user import UserStatus


class IdentityPolicies:
    """Politiques métier applicables aux identités."""

    @staticmethod
    def can_authenticate(
        status: UserStatus,
        is_email_verified: bool,
    ) -> bool:
        """Détermine si un compte peut être utilisé pour se connecter."""

        return (
            status == UserStatus.ACTIVE
            and is_email_verified
        )

    @staticmethod
    def can_activate(status: UserStatus) -> bool:
        """Détermine si un compte peut être activé."""

        return status == UserStatus.PENDING

    @staticmethod
    def can_suspend(status: UserStatus) -> bool:
        """Détermine si un compte peut être suspendu."""

        return status == UserStatus.ACTIVE

    @staticmethod
    def can_disable(status: UserStatus) -> bool:
        """Détermine si un compte peut être désactivé."""

        return status in (
            UserStatus.PENDING,
            UserStatus.ACTIVE,
            UserStatus.SUSPENDED,
        )
'@
}

foreach ($file in $files.GetEnumerator()) {
    $path = Join-Path $directory $file.Key
    Set-Content -Path $path -Value $file.Value -Encoding UTF8
    Write-Host "Cree : $path" -ForegroundColor Green
}

Write-Host "`nDomaine Identity cree." -ForegroundColor Cyan
