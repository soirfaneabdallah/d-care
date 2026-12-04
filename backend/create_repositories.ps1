
# Fichier : backend/create_email_verification_repository_tests.ps1

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$target = Join-Path $PSScriptRoot "tests\unit\test_email_verification_token_repository.py"

$content = @'
# Fichier : backend/tests/unit/test_email_verification_token_repository.py

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base
from app.models.user import User
from app.models.email_verification_token import EmailVerificationToken
from app.repositories.email_verification_token_repository import (
    EmailVerificationTokenRepository,
)


@pytest.fixture
def db():
    """Crée une base SQLite isolée pour chaque test."""

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        class_=Session,
        expire_on_commit=False,
    )

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def repository():
    return EmailVerificationTokenRepository()


@pytest.fixture
def now():
    return datetime.now(timezone.utc)


def create_token(
    db: Session,
    *,
    expires_at: datetime,
    used_at: datetime | None = None,
    revoked_at: datetime | None = None,
) -> EmailVerificationToken:
    """Insère un jeton réel dans la base de test."""

    token = EmailVerificationToken(
        id="token-test-001",
        user_id="user-test-001",
        token_hash="hash-test-001",
        expires_at=expires_at,
        used_at=used_at,
        revoked_at=revoked_at,
        created_at=datetime.now(timezone.utc),
    )

    db.add(token)
    db.flush()

    return token


def test_consume_if_active_consumes_valid_token(db, repository, now):
    """Un jeton actif et non expiré doit être consommé."""

    token = create_token(
        db,
        expires_at=now + timedelta(minutes=30),
    )

    result = repository.consume_if_active(
        db,
        token.id,
        now,
    )

    db.flush()
    db.expire(token, ["used_at"])

    assert result is True
    assert token.used_at is not None
    assert token.revoked_at is None


def test_consume_if_active_rejects_already_used_token(
    db,
    repository,
    now,
):
    """Un jeton déjà consommé ne doit pas être consommé une seconde fois."""

    token = create_token(
        db,
        expires_at=now + timedelta(minutes=30),
        used_at=now - timedelta(minutes=1),
    )

    result = repository.consume_if_active(
        db,
        token.id,
        now,
    )

    assert result is False


def test_consume_if_active_rejects_revoked_token(
    db,
    repository,
    now,
):
    """Un jeton révoqué ne doit pas être consommé."""

    token = create_token(
        db,
        expires_at=now + timedelta(minutes=30),
        revoked_at=now - timedelta(minutes=1),
    )

    result = repository.consume_if_active(
        db,
        token.id,
        now,
    )

    assert result is False


def test_consume_if_active_rejects_expired_token(
    db,
    repository,
    now,
):
    """Un jeton expiré ne doit pas être consommé."""

    token = create_token(
        db,
        expires_at=now - timedelta(minutes=1),
    )

    result = repository.consume_if_active(
        db,
        token.id,
        now,
    )

    assert result is False


def test_consume_if_active_rejects_second_consumption(
    db,
    repository,
    now,
):
    """La deuxième consommation du même jeton doit échouer."""

    token = create_token(
        db,
        expires_at=now + timedelta(minutes=30),
    )

    first_result = repository.consume_if_active(
        db,
        token.id,
        now,
    )

    second_result = repository.consume_if_active(
        db,
        token.id,
        now + timedelta(seconds=1),
    )

    db.flush()
    db.expire(token, ["used_at"])

    assert first_result is True
    assert second_result is False
    assert token.used_at is not None
'@

Set-Content -Path $target -Value $content -Encoding UTF8

Write-Host "Fichier de tests créé : $target" -ForegroundColor Green
