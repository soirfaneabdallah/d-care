# Fichier : backend/app/schemas/identity/user.py

import re

from pydantic import Field, field_validator

from app.models import UserStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class UserCreate(BaseSchema):
    """Provisionnement administratif d'un compte utilisateur."""
    email: str = Field(min_length=5, max_length=255)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone_number: str | None = Field(default=None, max_length=30)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Adresse e-mail invalide.")
        return value


class UserUpdate(BaseSchema):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone_number: str | None = Field(default=None, max_length=30)


class UserResponse(UUIDSchema, TimestampSchema):
    email: str
    first_name: str
    last_name: str
    phone_number: str | None = None
    status: UserStatus
    is_email_verified: bool
    is_totp_enabled: bool


class UserLogin(BaseSchema):
    email: str
    password: str = Field(min_length=1, max_length=256)


class TokenResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int | None = None


class PasswordChange(BaseSchema):
    current_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=12, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        checks = (
            any(c.islower() for c in value),
            any(c.isupper() for c in value),
            any(c.isdigit() for c in value),
            any(not c.isalnum() for c in value),
        )
        if not all(checks):
            raise ValueError(
                "Le mot de passe doit contenir une minuscule, "
                "une majuscule, un chiffre et un caractère spécial."
            )
        return value


class AccountActivation(BaseSchema):
    invitation_token: str = Field(min_length=20)
    new_password: str = Field(min_length=12, max_length=128)


class UserStatusUpdate(BaseSchema):
    status: UserStatus
