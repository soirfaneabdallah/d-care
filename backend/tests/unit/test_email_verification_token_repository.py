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
    """CrÃ©e une base SQLite isolÃ©e pour chaque test."""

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
    """InsÃ¨re un jeton rÃ©el dans la base de test."""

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
    """Un jeton actif et non expirÃ© doit Ãªtre consommÃ©."""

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
    """Un jeton dÃ©jÃ  consommÃ© ne doit pas Ãªtre consommÃ© une seconde fois."""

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
    """Un jeton rÃ©voquÃ© ne doit pas Ãªtre consommÃ©."""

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
    """Un jeton expirÃ© ne doit pas Ãªtre consommÃ©."""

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
    """La deuxiÃ¨me consommation du mÃªme jeton doit Ã©chouer."""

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
