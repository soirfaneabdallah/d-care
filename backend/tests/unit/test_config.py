
# ============================================================
# Fichier : backend/tests/unit/test_config.py
# Description : Tests unitaires de la configuration D-CARE
# ============================================================

import pytest
from pydantic import ValidationError

from app.core.config import Settings


class TestSettings:

    def test_default_configuration(self):
        config = Settings(_env_file=None)

        assert config.app_name == "D-CARE"
        assert config.environment == "development"
        assert config.debug is False
        assert config.database_url == "sqlite:///./d_care.db"

    def test_cors_origins_are_converted_to_list(self):
        config = Settings(
            _env_file=None,
            cors_origins="http://localhost:3000, https://example.com",
        )

        assert config.cors_origins_list == [
            "http://localhost:3000",
            "https://example.com",
        ]

    def test_empty_cors_origins(self):
        config = Settings(
            _env_file=None,
            cors_origins="",
        )

        assert config.cors_origins_list == []

    def test_production_requires_secret_key(self):
        with pytest.raises(ValidationError):
            Settings(
                _env_file=None,
                environment="production",
                secret_key=None,
                database_url="postgresql+psycopg://user:password@localhost/dcare",
            )

    def test_production_rejects_short_secret_key(self):
        with pytest.raises(ValidationError):
            Settings(
                _env_file=None,
                environment="production",
                secret_key="too-short",
                database_url="postgresql+psycopg://user:password@localhost/dcare",
            )

    def test_production_rejects_sqlite(self):
        with pytest.raises(ValidationError):
            Settings(
                _env_file=None,
                environment="production",
                secret_key="test-secret-key-for-d-care-production-2026",
                database_url="sqlite:///./d_care.db",
            )

    def test_production_rejects_debug_mode(self):
        with pytest.raises(ValidationError):
            Settings(
                _env_file=None,
                environment="production",
                secret_key="test-secret-key-for-d-care-production-2026",
                database_url="postgresql+psycopg://user:password@localhost/dcare",
                debug=True,
            )

    def test_valid_production_configuration(self):
        config = Settings(
            _env_file=None,
            environment="production",
            secret_key="test-secret-key-for-d-care-production-2026",
            database_url="postgresql+psycopg://user:password@localhost/dcare",
            debug=False,
        )

        assert config.environment == "production"
        assert config.debug is False
        assert config.database_url.startswith("postgresql")
