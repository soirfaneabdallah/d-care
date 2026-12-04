# Fichier : backend/app/domain/identity/exceptions.py


class IdentityDomainError(Exception):
    """Erreur gÃ©nÃ©rale du domaine Identity."""


class AccountAlreadyExistsError(IdentityDomainError):
    """Un compte existe dÃ©jÃ  avec cette adresse e-mail."""


class AccountNotFoundError(IdentityDomainError):
    """Le compte demandÃ© n'existe pas."""


class AccountNotActiveError(IdentityDomainError):
    """Le compte n'est pas actif."""


class EmailNotVerifiedError(IdentityDomainError):
    """L'adresse e-mail n'est pas vÃ©rifiÃ©e."""


class InvalidCredentialsError(IdentityDomainError):
    """Les identifiants fournis sont incorrects."""


class PasswordPolicyError(IdentityDomainError):
    """Le mot de passe ne respecte pas la politique de sÃ©curitÃ©."""


class InvalidAccountTransitionError(IdentityDomainError):
    """La transition demandÃ©e est interdite."""


class EmailAlreadyVerifiedError(IdentityDomainError):
    """L'adresse e-mail est dÃ©jÃ  vÃ©rifiÃ©e."""


class InvalidEmailVerificationTokenError(IdentityDomainError):
    """Le jeton est invalide, utilisÃ© ou rÃ©voquÃ©."""


class ExpiredEmailVerificationTokenError(IdentityDomainError):
    """Le jeton de vÃ©rification a expirÃ©."""


class InvalidRefreshTokenError(IdentityDomainError):
    """Jeton de renouvellement invalide ou expirÃ©."""


class RefreshTokenReuseError(IdentityDomainError):
    """RÃ©utilisation dÃ©tectÃ©e d'un jeton dÃ©jÃ  consommÃ©."""


class AccountLockedError(AccountNotActiveError):
    """Compte temporairement verrouillÃ© aprÃ¨s plusieurs Ã©checs de connexion."""
    pass
