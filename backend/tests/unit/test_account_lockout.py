# Fichier : backend/tests/unit/test_account_lockout.py

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
import app.core.security as security
import app.domain.identity.use_cases.authenticate_user as auth_module

from app.core.database import Base
from app.domain.identity.exceptions import (
    AccountLockedError,
    InvalidCredentialsError,
)
from app.domain.identity.use_cases.authenticate_user import AuthenticateUser
from app.models.user import User, UserStatus


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def user(db):
    now = datetime.now(timezone.utc)
    account = User(
        id=str(uuid4()),
        email=f"lockout-{uuid4().hex}@example.com",
        first_name="Test",
        last_name="Lockout",
        password_hash="test-password-hash",
        phone_number=None,
        status=UserStatus.ACTIVE,
        is_email_verified=True,
        is_totp_enabled=False,
        failed_login_attempts=0,
        locked_until=None,
        created_at=now,
        updated_at=now,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@pytest.fixture
def authenticator(monkeypatch):
    monkeypatch.setattr(
        security.settings,
        "secret_key",
        "dcare-test-secret-key-long-enough-for-tests-123456789",
    )
    return AuthenticateUser()


def test_account_locks_after_five_failed_attempts(
    db, user, authenticator, monkeypatch
):
    monkeypatch.setattr(auth_module, "verify_password", lambda *_: False)

    for _ in range(4):
        with pytest.raises(InvalidCredentialsError):
            authenticator.execute(
                db,
                email=user.email,
                password="wrong-password",
            )

    db.refresh(user)
    assert user.failed_login_attempts == 4
    assert user.locked_until is None

    with pytest.raises(AccountLockedError):
        authenticator.execute(
            db,
            email=user.email,
            password="wrong-password",
        )

    db.refresh(user)
    assert user.failed_login_attempts == 5
    assert user.locked_until is not None


def test_locked_account_rejects_correct_password(
    db, user, authenticator, monkeypatch
):
    user.failed_login_attempts = 5
    user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=15)
    db.commit()

    monkeypatch.setattr(auth_module, "verify_password", lambda *_: True)

    with pytest.raises(AccountLockedError):
        authenticator.execute(
            db,
            email=user.email,
            password="correct-password",
        )


def test_expired_lock_is_cleared_and_login_succeeds(
    db, user, authenticator, monkeypatch
):
    user.failed_login_attempts = 5
    user.locked_until = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()

    monkeypatch.setattr(auth_module, "verify_password", lambda *_: True)

    result = authenticator.execute(
        db,
        email=user.email,
        password="correct-password",
    )

    db.refresh(user)

    assert result["access_token"]
    assert result["refresh_token"]
    assert user.failed_login_attempts == 0
    assert user.locked_until is None


def test_successful_login_resets_failed_attempt_counter(
    db, user, authenticator, monkeypatch
):
    user.failed_login_attempts = 3
    db.commit()

    monkeypatch.setattr(auth_module, "verify_password", lambda *_: True)

    result = authenticator.execute(
        db,
        email=user.email,
        password="correct-password",
    )

    db.refresh(user)

    assert result["access_token"]
    assert user.failed_login_attempts == 0
    assert user.locked_until is None


def test_failed_attempt_counter_is_per_account(
    db, user, authenticator, monkeypatch
):
    another_user = User(
        id=str(uuid4()),
        email=f"another-{uuid4().hex}@example.com",
        first_name="Another",
        last_name="User",
        password_hash="test-password-hash",
        status=UserStatus.ACTIVE,
        is_email_verified=True,
        is_totp_enabled=False,
        failed_login_attempts=0,
    )
    db.add(another_user)
    db.commit()

    monkeypatch.setattr(auth_module, "verify_password", lambda *_: False)

    with pytest.raises(InvalidCredentialsError):
        authenticator.execute(
            db,
            email=user.email,
            password="wrong-password",
        )

    db.refresh(user)
    db.refresh(another_user)

    assert user.failed_login_attempts == 1
    assert another_user.failed_login_attempts == 0
