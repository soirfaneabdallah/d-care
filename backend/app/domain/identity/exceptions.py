# Fichier : backend/app/domain/identity/exceptions.py

"""Exceptions mÃ©tier du domaine Identity."""


class IdentityDomainError(Exception):
    """Exception de base du domaine Identity."""


class AccountAlreadyExistsError(IdentityDomainError):
    """Un compte avec cette identitÃ© existe dÃ©jÃ ."""


class AccountNotFoundError(IdentityDomainError):
    """Le compte demandÃ© est introuvable."""


class AccountNotActiveError(IdentityDomainError):
    """Le compte n'est pas actif."""


class EmailNotVerifiedError(IdentityDomainError):
    """L'adresse e-mail n'est pas vÃ©rifiÃ©e."""


class InvalidCredentialsError(IdentityDomainError):
    """Les identifiants fournis sont invalides."""


class PasswordPolicyError(IdentityDomainError):
    """Le mot de passe ne respecte pas les rÃ¨gles de sÃ©curitÃ©."""


class InvalidAccountTransitionError(IdentityDomainError):
    """La transition demandÃ©e est interdite."""
