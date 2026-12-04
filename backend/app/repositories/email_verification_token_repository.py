# Fichier : backend/app/repositories/email_verification_token_repository.py

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.email_verification_token import EmailVerificationToken


class EmailVerificationTokenRepository:
    """AccÃ¨s aux jetons de vÃ©rification d'adresse e-mail."""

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

    def revoke_active_for_user(
        self,
        db: Session,
        user_id: str,
        revoked_at,
    ) -> None:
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
