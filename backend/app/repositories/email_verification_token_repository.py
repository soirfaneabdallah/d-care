
# Fichier : backend/app/repositories/email_verification_token_repository.py

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.email_verification_token import EmailVerificationToken


class EmailVerificationTokenRepository:
    """Accès aux jetons de vérification d'adresse e-mail."""

    def get_by_hash(
        self,
        db: Session,
        token_hash: str,
    ) -> EmailVerificationToken | None:
        statement = (
            select(EmailVerificationToken)
            .where(EmailVerificationToken.token_hash == token_hash)
            .with_for_update()
        )

        return db.scalar(statement)

    def consume_if_active(
        self,
        db: Session,
        token_id: str,
        now: datetime,
    ) -> bool:
        """Consomme atomiquement un jeton encore valide."""

        statement = (
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.id == token_id,
                EmailVerificationToken.used_at.is_(None),
                EmailVerificationToken.revoked_at.is_(None),
                EmailVerificationToken.expires_at > now,
            )
            .values(used_at=now)
            .execution_options(synchronize_session=False)
        )

        result = db.execute(statement)

        return result.rowcount == 1

    def revoke_active_for_user(
        self,
        db: Session,
        user_id: str,
        revoked_at: datetime,
    ) -> None:
        """Révoque les jetons encore actifs d'un utilisateur."""

        statement = (
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.used_at.is_(None),
                EmailVerificationToken.revoked_at.is_(None),
            )
            .values(revoked_at=revoked_at)
        )

        db.execute(statement)

    def add(
        self,
        db: Session,
        token: EmailVerificationToken,
    ) -> EmailVerificationToken:
        db.add(token)
        return token
