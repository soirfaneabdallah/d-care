
# ============================================================
# Fichier : backend/app/core/security.py
# Description : Sécurité, mots de passe et jetons JWT
# ============================================================

from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import (
    HashingError,
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)

from app.core.config import settings


# Configuration Argon2id
password_hasher = PasswordHasher()


TokenType = Literal["access", "refresh"]


def hash_password(password: str) -> str:
    """
    Hache un mot de passe avec Argon2id.

    Les mots de passe ne doivent jamais être stockés en clair.
    """

    if len(password) < 12:
        raise ValueError(
            "Le mot de passe doit contenir au moins 12 caractères."
        )

    if len(password) > 1024:
        raise ValueError("Le mot de passe est trop long.")

    try:
        return password_hasher.hash(password)
    except HashingError as exc:
        raise RuntimeError(
            "Impossible de sécuriser le mot de passe."
        ) from exc


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Vérifie un mot de passe à partir de son empreinte Argon2id."""

    try:
        return password_hasher.verify(
            hashed_password,
            plain_password,
        )
    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False


def _get_signing_key() -> str:
    """Récupère la clé de signature JWT."""

    if not settings.secret_key:
        raise RuntimeError(
            "SECRET_KEY n'est pas configurée. "
            "Définissez cette variable dans l'environnement."
        )

    if settings.environment == "production" and len(settings.secret_key) < 32:
        raise RuntimeError(
            "SECRET_KEY doit contenir au moins 32 caractères."
        )

    return settings.secret_key


def create_token(
    subject: str,
    token_type: TokenType,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Crée un JWT d'accès ou de renouvellement.

    Le stockage, la rotation et la révocation des jetons de
    renouvellement seront gérés par le service d'authentification.
    """

    if not subject.strip():
        raise ValueError("Le sujet du jeton ne peut pas être vide.")

    if expires_delta is None:
        if token_type == "access":
            expires_delta = timedelta(
                minutes=settings.access_token_expire_minutes
            )
        else:
            expires_delta = timedelta(
                days=settings.refresh_token_expire_days
            )

    now = datetime.now(timezone.utc)
    expiration = now + expires_delta

    payload = {
        "sub": subject,
        "type": token_type,
        "jti": str(uuid4()),
        "iat": now,
        "exp": expiration,
    }

    return jwt.encode(
        payload,
        _get_signing_key(),
        algorithm=settings.jwt_algorithm,
    )


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Crée un jeton d'accès de courte durée."""

    return create_token(
        subject=subject,
        token_type="access",
        expires_delta=expires_delta,
    )


def create_refresh_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Crée un jeton de renouvellement."""

    return create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=expires_delta,
    )


def decode_token(
    token: str,
    expected_type: TokenType | None = None,
) -> dict:
    """
    Vérifie la signature et les dates de validité d'un JWT.

    Si expected_type est renseigné, le type du jeton doit
    également correspondre.
    """

    try:
        payload = jwt.decode(
            token,
            _get_signing_key(),
            algorithms=[settings.jwt_algorithm],
            options={
                "require": ["sub", "exp", "iat", "jti", "type"],
            },
        )

        if not isinstance(payload.get("sub"), str):
            raise ValueError("Sujet du jeton invalide.")

        if not isinstance(payload.get("jti"), str):
            raise ValueError("Identifiant du jeton invalide.")

        if payload.get("type") not in ("access", "refresh"):
            raise ValueError("Type de jeton invalide.")

        if expected_type and payload["type"] != expected_type:
            raise ValueError("Type de jeton non autorisé.")

        return payload

    except jwt.InvalidTokenError as exc:
        raise ValueError("Jeton invalide ou expiré.") from exc
