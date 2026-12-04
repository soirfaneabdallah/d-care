# Fichier : backend/tests/integration/test_email_verification_integration.py

import hashlib

from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.models import User, UserStatus, EmailVerificationToken
from app.domain.identity.exceptions import (
    ExpiredEmailVerificationTokenError,
    InvalidEmailVerificationTokenError,
)
from app.domain.identity.use_cases.generate_email_verification import (
    GenerateEmailVerification,
)
from app.domain.identity.use_cases.verify_email import VerifyEmail


@pytest.fixture
def db():
    """CrÃ©e une base SQLite temporaire pour chaque test."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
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
def user(db):
    """CrÃ©e un utilisateur rÃ©el dans la base temporaire."""

    new_user = User(
        email="integration@example.com",
        first_name="Integration",
        last_name="Test",
        status=UserStatus.PENDING,
        is_email_verified=False,
        is_totp_enabled=False,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def test_complete_email_verification_flow(db, user):
    """Teste le cycle complet de gÃ©nÃ©ration et vÃ©rification."""

    generator = GenerateEmailVerification()
    verifier = VerifyEmail()

    raw_token = generator.execute(db, user.id)

    assert isinstance(raw_token, str)
    assert len(raw_token) > 20

    stored_token = db.scalar(
        select(EmailVerificationToken).where(
            EmailVerificationToken.user_id == user.id
        )
    )

    assert stored_token is not None

    expected_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    assert stored_token.token_hash == expected_hash
    assert stored_token.token_hash != raw_token
    assert stored_token.used_at is None
    assert stored_token.revoked_at is None

    assert user.is_email_verified is False

    verified_user = verifier.execute(db, raw_token)

    assert verified_user.id == user.id
    assert verified_user.is_email_verified is True

    # VÃ©rifier l'adresse ne doit pas activer le compte.
    assert verified_user.status == UserStatus.PENDING

    db.refresh(stored_token)
    assert stored_token.used_at is not None


def test_email_verification_token_cannot_be_reused(db, user):
    """Un jeton dÃ©jÃ  consommÃ© ne peut pas Ãªtre rÃ©utilisÃ©."""

    raw_token = GenerateEmailVerification().execute(db, user.id)

    verifier = VerifyEmail()
    verifier.execute(db, raw_token)

    with pytest.raises(InvalidEmailVerificationTokenError):
        verifier.execute(db, raw_token)


def test_expired_email_verification_token_is_rejected(db, user):
    """Un jeton expirÃ© ne permet pas de vÃ©rifier l'adresse."""

    raw_token = GenerateEmailVerification().execute(db, user.id)

    stored_token = db.scalar(
        select(EmailVerificationToken).where(
            EmailVerificationToken.user_id == user.id
        )
    )

    stored_token.expires_at = (
        datetime.now(timezone.utc) - timedelta(minutes=1)
    )

    db.commit()

    with pytest.raises(ExpiredEmailVerificationTokenError):
        VerifyEmail().execute(db, raw_token)

    db.refresh(user)

    assert user.is_email_verified is False
    assert user.status == UserStatus.PENDING


def test_new_token_revokes_previous_token(db, user):
    """La gÃ©nÃ©ration d'un nouveau jeton rÃ©voque l'ancien."""

    generator = GenerateEmailVerification()

    first_token = generator.execute(db, user.id)
    second_token = generator.execute(db, user.id)

    assert first_token != second_token

    tokens = db.scalars(
        select(EmailVerificationToken)
        .where(EmailVerificationToken.user_id == user.id)
        .order_by(EmailVerificationToken.created_at)
    ).all()

    assert len(tokens) == 2
    assert tokens[0].revoked_at is not None
    assert tokens[1].revoked_at is None

    with pytest.raises(InvalidEmailVerificationTokenError):
        VerifyEmail().execute(db, first_token)

    verified_user = VerifyEmail().execute(db, second_token)

    assert verified_user.is_email_verified is True
    assert verified_user.status == UserStatus.PENDING
