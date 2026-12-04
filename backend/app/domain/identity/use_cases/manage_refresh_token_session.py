# Fichier : backend/app/domain/identity/use_cases/manage_refresh_token_session.py
# Description : CrÃ©ation, rotation et rÃ©vocation des sessions Refresh Token

import hashlib
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.domain.identity.exceptions import (
    AccountNotActiveError,
    EmailNotVerifiedError,
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
)
from app.models.user import UserStatus
from app.services.refresh_token_service import RefreshTokenService
from app.services.user_service import UserService


class ManageRefreshTokenSession:
    """GÃ¨re les sessions persistantes de renouvellement."""

    def __init__(self) -> None:
        self.token_service = RefreshTokenService()
        self.user_service = UserService()

    @staticmethod
    def _hash_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _expiration(payload: dict) -> datetime:
        return datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc,
        )

    def _check_user(self, user) -> None:
        if user is None:
            raise InvalidRefreshTokenError("Session invalide.")

        if not user.is_email_verified:
            raise EmailNotVerifiedError(
                "Veuillez vÃ©rifier votre adresse e-mail."
            )

        if user.status != UserStatus.ACTIVE:
            raise AccountNotActiveError(
                "Votre compte n'est pas actif."
            )

    def create_session(
        self,
        db: Session,
        user_id: str,
    ) -> str:
        """CrÃ©e un Refresh Token et enregistre uniquement son hash."""

        try:
            user = self.user_service.get_by_id(db, user_id)
            self._check_user(user)

            raw_token = create_refresh_token(subject=user_id)
            payload = decode_token(raw_token, expected_type="refresh")

            self.token_service.create(
                db,
                {
                    "user_id": user_id,
                    "token_hash": self._hash_token(raw_token),
                    "expires_at": self._expiration(payload),
                },
            )

            db.commit()
            return raw_token

        except Exception:
            db.rollback()
            raise

    def refresh_session(
        self,
        db: Session,
        raw_token: str,
    ) -> dict[str, str]:
        """Renouvelle une session et consomme atomiquement l'ancien jeton."""

        try:
            payload = decode_token(
                raw_token,
                expected_type="refresh",
            )
        except ValueError as exc:
            raise InvalidRefreshTokenError(
                "Jeton de renouvellement invalide ou expirÃ©."
            ) from exc

        now = self._now()
        token_hash = self._hash_token(raw_token)

        try:
            current = self.token_service.get_by_hash(
                db,
                token_hash,
            )

            if current is None:
                raise InvalidRefreshTokenError(
                    "Session de renouvellement introuvable."
                )

            user_id = current.user_id

            if payload["sub"] != user_id:
                raise InvalidRefreshTokenError(
                    "Le propriÃ©taire du jeton est invalide."
                )

            if current.revoked_at is not None:
                self.token_service.revoke_all_active_for_user(
                    db,
                    user_id=user_id,
                    now=now,
                )
                db.commit()
                raise RefreshTokenReuseError(
                    "RÃ©utilisation d'un jeton rÃ©voquÃ© dÃ©tectÃ©e. "
                    "Toutes les sessions ont Ã©tÃ© rÃ©voquÃ©es."
                )

            expires_at = current.expires_at
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)

            if expires_at <= now:
                raise InvalidRefreshTokenError(
                    "La session de renouvellement a expirÃ©."
                )

            user = self.user_service.get_by_id(db, user_id)
            self._check_user(user)

            consumed = self.token_service.revoke_if_active(
                db,
                token_id=current.id,
                now=now,
            )

            if not consumed:
                db.rollback()

                current = self.token_service.get_by_hash(
                    db,
                    token_hash,
                )

                if current is not None and current.revoked_at is not None:
                    self.token_service.revoke_all_active_for_user(
                        db,
                        user_id=user_id,
                        now=now,
                    )
                    db.commit()
                    raise RefreshTokenReuseError(
                        "RÃ©utilisation concurrente dÃ©tectÃ©e. "
                        "Toutes les sessions ont Ã©tÃ© rÃ©voquÃ©es."
                    )

                raise InvalidRefreshTokenError(
                    "Le jeton ne peut plus Ãªtre renouvelÃ©."
                )

            new_refresh_token = create_refresh_token(
                subject=user_id
            )
            new_payload = decode_token(
                new_refresh_token,
                expected_type="refresh",
            )

            new_record = self.token_service.create(
                db,
                {
                    "user_id": user_id,
                    "token_hash": self._hash_token(new_refresh_token),
                    "expires_at": self._expiration(new_payload),
                },
            )

            current.replaced_by_id = new_record.id

            new_access_token = create_access_token(
                subject=user_id
            )

            db.commit()

            return {
                "access_token": new_access_token,
                "refresh_token": new_refresh_token,
                "token_type": "bearer",
            }

        except (RefreshTokenReuseError, InvalidRefreshTokenError):
            raise

        except Exception:
            db.rollback()
            raise

    def revoke_session(
        self,
        db: Session,
        raw_token: str,
    ) -> bool:
        """RÃ©voque une session. Une dÃ©connexion inconnue reste sans effet."""

        try:
            payload = decode_token(
                raw_token,
                expected_type="refresh",
            )
        except ValueError:
            return False

        now = self._now()
        token_hash = self._hash_token(raw_token)

        try:
            current = self.token_service.get_by_hash(
                db,
                token_hash,
            )

            if current is None or current.user_id != payload["sub"]:
                return False

            if current.revoked_at is not None:
                return False

            revoked = self.token_service.revoke_if_active(
                db,
                token_id=current.id,
                now=now,
            )

            db.commit()
            return revoked

        except Exception:
            db.rollback()
            raise
