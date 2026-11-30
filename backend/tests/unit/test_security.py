
# ============================================================
# Fichier : backend/tests/unit/test_security.py
# Description : Tests unitaires du module de sécurité
# ============================================================

import pytest

from app.core import security
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


@pytest.fixture(autouse=True)
def configure_test_secret(monkeypatch):
    """Configure une clé JWT fictive pour les tests."""
    monkeypatch.setattr(
        security.settings,
        "secret_key",
        "test-secret-key-for-d-care-unit-tests-2026",
    )


class TestPasswordSecurity:

    def test_hash_password_returns_hash(self):
        password = "Dcare-Test-2026!Secure"

        hashed = hash_password(password)

        assert hashed != password
        assert hashed.startswith("$argon2id$")

    def test_verify_correct_password(self):
        password = "Dcare-Test-2026!Secure"
        hashed = hash_password(password)

        assert verify_password(password, hashed) is True

    def test_verify_incorrect_password(self):
        hashed = hash_password("Dcare-Test-2026!Secure")

        assert verify_password("Incorrect-Password-123", hashed) is False

    def test_hash_password_rejects_short_password(self):
        with pytest.raises(ValueError):
            hash_password("Short123!")

    def test_hash_password_rejects_too_long_password(self):
        password = "A" * 1025

        with pytest.raises(ValueError):
            hash_password(password)

    def test_verify_invalid_hash_returns_false(self):
        assert verify_password(
            "Dcare-Test-2026!Secure",
            "invalid-hash",
        ) is False


class TestJWT:

    def test_create_access_token(self):
        token = create_access_token("test-user")

        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_refresh_token(self):
        token = create_refresh_token("test-user")

        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_access_token(self):
        token = create_access_token("test-user")

        payload = decode_token(token, expected_type="access")

        assert payload["sub"] == "test-user"
        assert payload["type"] == "access"
        assert "jti" in payload
        assert "exp" in payload

    def test_decode_refresh_token(self):
        token = create_refresh_token("test-user")

        payload = decode_token(token, expected_type="refresh")

        assert payload["sub"] == "test-user"
        assert payload["type"] == "refresh"

    def test_access_token_cannot_be_used_as_refresh_token(self):
        token = create_access_token("test-user")

        with pytest.raises(ValueError):
            decode_token(token, expected_type="refresh")

    def test_refresh_token_cannot_be_used_as_access_token(self):
        token = create_refresh_token("test-user")

        with pytest.raises(ValueError):
            decode_token(token, expected_type="access")

    def test_invalid_token_is_rejected(self):
        with pytest.raises(ValueError):
            decode_token("invalid.jwt.token")

    def test_empty_subject_is_rejected(self):
        with pytest.raises(ValueError):
            create_access_token("   ")
