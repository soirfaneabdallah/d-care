
# Fichier : scripts/create_identity_use_cases.ps1

$ErrorActionPreference = "Stop"

$directory = "backend\app\domain\identity"
$useCasesDirectory = Join-Path $directory "use_cases"

New-Item -ItemType Directory -Path $useCasesDirectory -Force | Out-Null

$files = @{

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
    """Le compte n'est pas actif."""


class EmailNotVerifiedError(IdentityDomainError):
    """L'adresse e-mail n'est pas vérifiée."""


class InvalidCredentialsError(IdentityDomainError):
    """Les identifiants fournis sont invalides."""


class PasswordPolicyError(IdentityDomainError):
    """Le mot de passe ne respecte pas les règles de sécurité."""


class InvalidAccountTransitionError(IdentityDomainError):
    """La transition demandée est interdite."""
'@

    "use_cases\__init__.py" = @'
# Fichier : backend/app/domain/identity/use_cases/__init__.py

"""Cas d'utilisation du domaine Identity."""

from app.domain.identity.use_cases.activate_account import ActivateAccount
from app.domain.identity.use_cases.suspend_account import SuspendAccount
from app.domain.identity.use_cases.disable_account import DisableAccount

__all__ = [
    "ActivateAccount",
    "SuspendAccount",
    "DisableAccount",
]
'@

    "use_cases\activate_account.py" = @'
# Fichier : backend/app/domain/identity/use_cases/activate_account.py

"""Cas d'utilisation : activation d'un compte."""

from sqlalchemy.orm import Session

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    InvalidAccountTransitionError,
)
from app.domain.identity.policies import IdentityPolicies
from app.models.user import User, UserStatus
from app.services.user_service import UserService


class ActivateAccount:
    """Active un compte utilisateur en attente."""

    def __init__(self) -> None:
        self.user_service = UserService()

    def execute(self, db: Session, user_id: str) -> User:
        user = self.user_service.get_by_id(db, user_id)

        if user is None:
            raise AccountNotFoundError(
                f"Compte utilisateur introuvable : {user_id}"
            )

        if not IdentityPolicies.can_activate(user.status):
            raise InvalidAccountTransitionError(
                f"Impossible d'activer un compte avec le statut {user.status.value}."
            )

        return self.user_service.update(
            db,
            db_obj=user,
            obj_in={"status": UserStatus.ACTIVE},
        )
'@

    "use_cases\suspend_account.py" = @'
# Fichier : backend/app/domain/identity/use_cases/suspend_account.py

"""Cas d'utilisation : suspension d'un compte."""

from sqlalchemy.orm import Session

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    InvalidAccountTransitionError,
)
from app.domain.identity.policies import IdentityPolicies
from app.models.user import User, UserStatus
from app.services.user_service import UserService


class SuspendAccount:
    """Suspend un compte utilisateur actif."""

    def __init__(self) -> None:
        self.user_service = UserService()

    def execute(self, db: Session, user_id: str) -> User:
        user = self.user_service.get_by_id(db, user_id)

        if user is None:
            raise AccountNotFoundError(
                f"Compte utilisateur introuvable : {user_id}"
            )

        if not IdentityPolicies.can_suspend(user.status):
            raise InvalidAccountTransitionError(
                f"Impossible de suspendre un compte avec le statut {user.status.value}."
            )

        return self.user_service.update(
            db,
            db_obj=user,
            obj_in={"status": UserStatus.SUSPENDED},
        )
'@

    "use_cases\disable_account.py" = @'
# Fichier : backend/app/domain/identity/use_cases/disable_account.py

"""Cas d'utilisation : désactivation d'un compte."""

from sqlalchemy.orm import Session

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    InvalidAccountTransitionError,
)
from app.domain.identity.policies import IdentityPolicies
from app.models.user import User, UserStatus
from app.services.user_service import UserService


class DisableAccount:
    """Désactive un compte utilisateur."""

    def __init__(self) -> None:
        self.user_service = UserService()

    def execute(self, db: Session, user_id: str) -> User:
        user = self.user_service.get_by_id(db, user_id)

        if user is None:
            raise AccountNotFoundError(
                f"Compte utilisateur introuvable : {user_id}"
            )

        if not IdentityPolicies.can_disable(user.status):
            raise InvalidAccountTransitionError(
                f"Impossible de désactiver un compte avec le statut {user.status.value}."
            )

        return self.user_service.update(
            db,
            db_obj=user,
            obj_in={"status": UserStatus.DISABLED},
        )
'@
}

foreach ($entry in $files.GetEnumerator()) {
    $path = Join-Path $directory $entry.Key
    $parent = Split-Path $path -Parent

    New-Item -ItemType Directory -Path $parent -Force | Out-Null

    Set-Content -Path $path -Value $entry.Value -Encoding UTF8

    Write-Host "Cree : $path" -ForegroundColor Green
}

Write-Host "`nCas d'utilisation Identity crees." -ForegroundColor Cyan
