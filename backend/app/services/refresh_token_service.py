# Fichier : backend/app/services/refresh_token_service.py
# Description : Gestion mÃ©tier des sessions Refresh Token

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken
from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from app.services.base_service import BaseService


class RefreshTokenService(BaseService[RefreshToken]):
    """Service de gestion des sessions de renouvellement."""

    def __init__(self) -> None:
        self.repository = RefreshTokenRepository()
        super().__init__(self.repository)

    def get_by_hash(
        self,
        db: Session,
        token_hash: str,
    ) -> RefreshToken | None:
        return self.repository.get_by_hash(db, token_hash)

    def revoke_if_active(
        self,
        db: Session,
        *,
        token_id: str,
        now: datetime,
    ) -> bool:
        return self.repository.revoke_if_active(
            db,
            token_id=token_id,
            now=now,
        )

    def revoke_all_active_for_user(
        self,
        db: Session,
        *,
        user_id: str,
        now: datetime,
    ) -> int:
        return self.repository.revoke_all_active_for_user(
            db,
            user_id=user_id,
            now=now,
        )
