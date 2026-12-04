# Fichier : backend/app/repositories/refresh_token_repository.py
# Description : AccÃ¨s aux donnÃ©es des sessions Refresh Token

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken
from app.repositories.base import BaseRepository


class RefreshTokenRepository(BaseRepository[RefreshToken]):
    """Repository spÃ©cialisÃ© dans les sessions de renouvellement."""

    def __init__(self) -> None:
        super().__init__(RefreshToken)

    def get_by_hash(
        self,
        db: Session,
        token_hash: str,
    ) -> RefreshToken | None:
        statement = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        )
        return db.scalar(statement)

    def revoke_if_active(
        self,
        db: Session,
        *,
        token_id: str,
        now: datetime,
    ) -> bool:
        """RÃ©voque atomiquement un jeton encore valide."""

        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.id == token_id,
                RefreshToken.revoked_at.is_(None),
                RefreshToken.expires_at > now,
            )
            .values(revoked_at=now)
            .execution_options(synchronize_session=False)
        )

        result = db.execute(statement)
        return result.rowcount == 1

    def revoke_all_active_for_user(
        self,
        db: Session,
        *,
        user_id: str,
        now: datetime,
    ) -> int:
        """RÃ©voque toutes les sessions non encore rÃ©voquÃ©es."""

        statement = (
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
            .execution_options(synchronize_session=False)
        )

        result = db.execute(statement)
        return result.rowcount or 0
