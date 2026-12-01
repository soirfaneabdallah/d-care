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
