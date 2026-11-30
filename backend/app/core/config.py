
# ============================================================
# Fichier : backend/app/core/config.py
# Description : Configuration centrale de D-CARE
# ============================================================

from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres centralisés de l'application D-CARE."""

    model_config = SettingsConfigDict(
        env_file=".env",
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

    # CORS : origines séparées par des virgules dans le fichier .env
    cors_origins: str = "http://localhost:3000,http://localhost:8080"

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
        """Empêche le démarrage en production avec une configuration faible."""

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

        return self


@lru_cache
def get_settings() -> Settings:
    """Retourne une instance unique de la configuration."""
    return Settings()


settings = get_settings()
