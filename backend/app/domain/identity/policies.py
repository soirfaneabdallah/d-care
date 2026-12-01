# Fichier : backend/app/domain/identity/policies.py

"""RÃ¨gles mÃ©tier relatives aux comptes utilisateurs."""

from app.models.user import UserStatus


class IdentityPolicies:
    """Politiques mÃ©tier applicables aux identitÃ©s."""

    @staticmethod
    def can_authenticate(
        status: UserStatus,
        is_email_verified: bool,
    ) -> bool:
        """DÃ©termine si un compte peut Ãªtre utilisÃ© pour se connecter."""

        return (
            status == UserStatus.ACTIVE
            and is_email_verified
        )

    @staticmethod
    def can_activate(status: UserStatus) -> bool:
        """DÃ©termine si un compte peut Ãªtre activÃ©."""

        return status == UserStatus.PENDING

    @staticmethod
    def can_suspend(status: UserStatus) -> bool:
        """DÃ©termine si un compte peut Ãªtre suspendu."""

        return status == UserStatus.ACTIVE

    @staticmethod
    def can_disable(status: UserStatus) -> bool:
        """DÃ©termine si un compte peut Ãªtre dÃ©sactivÃ©."""

        return status in (
            UserStatus.PENDING,
            UserStatus.ACTIVE,
            UserStatus.SUSPENDED,
        )
