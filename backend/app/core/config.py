
# Fichier : backend/app/core/config.py
# Description : Configuration centrale de D-CARE

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres centralisés de l'application D-CARE."""

    model_config = SettingsConfigDict(
        env_file=".env.dcare",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "D-CARE"
    app_version: str = "1.0.0"
    environment: Literal["development", "testing", "production"] = "development"
    debug: bool = False

    # Base de données
    database_url: str = "sqlite:///./d_care.db"

    # Sécurité
    secret_key: str | None = None
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    max_failed_login_attempts: int = 5
    login_lockout_minutes: int = 15

    redis_url: str = "redis://localhost:6379/0"
    trusted_proxy_ips: str = ""
    rate_limit_redis_prefix: str = "dcare:rate-limit"



    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:8080"

    # Configuration SMTP
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    smtp_sender_email: str | None = None
    smtp_sender_name: str = "D-CARE"
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False

    # Frontend
    frontend_base_url: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        """Retourne les origines CORS sous forme de liste."""
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @model_validator(mode="after")
    def validate_production_settings(self):
        """Valide les paramètres de production et les durées des jetons."""

        if self.environment == "production":
            if not self.secret_key or len(self.secret_key) < 32:
                raise ValueError(
                    "En production, SECRET_KEY doit contenir "
                    "au moins 32 caractères."
                )

            if self.database_url.startswith("sqlite"):
                raise ValueError(
                    "PostgreSQL est requis en environnement de production."
                )

            if self.debug:
                raise ValueError(
                    "Le mode DEBUG doit être désactivé en production."
                )

        if self.access_token_expire_minutes <= 0:
            raise ValueError(
                "La durée du jeton d'accès doit être positive."
            )

        if self.refresh_token_expire_days <= 0:
            raise ValueError(
                "La durée du jeton de renouvellement doit être positive."
            )

        if not 1 <= self.smtp_port <= 65535:
            raise ValueError("Le port SMTP doit être compris entre 1 et 65535.")

        if self.smtp_use_tls and self.smtp_use_ssl:
            raise ValueError(
                "SMTP_USE_TLS et SMTP_USE_SSL ne peuvent pas être activés "
                "simultanément."
            )

        return self


@lru_cache
def get_settings() -> Settings:
    """Retourne une instance unique de la configuration."""
    return Settings()


settings = get_settings()
