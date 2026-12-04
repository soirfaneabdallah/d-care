# Fichier : backend/tests/unit/test_refresh_token_sessions.py

import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
import app.core.security as security

from app.core.database import Base
from app.domain.identity.exceptions import (
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
)
from app.domain.identity.use_cases.manage_refresh_token_session import (
    ManageRefreshTokenSession,
)
from app.models.refresh_token import RefreshToken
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
def manager(monkeypatch):
    monkeypatch.setattr(
        security.settings,
        "secret_key",
        "dcare-test-secret-key-long-enough-for-tests-123456789",
    )
    return ManageRefreshTokenSession()


@pytest.fixture
def user(db):
    now = datetime.now(timezone.utc)
    account = User(
        id=str(uuid4()),
        email=f"test-{uuid4().hex}@example.com",
        first_name="Test",
        last_name="User",
        password_hash=None,
        phone_number=None,
        status=UserStatus.ACTIVE,
        is_email_verified=True,
        is_totp_enabled=False,
        created_at=now,
        updated_at=now,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def get_refresh_record(db, raw_token):
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    return db.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )


def test_create_session_stores_only_token_hash(db, manager, user):
    raw_token = manager.create_session(db, user.id)

    record = get_refresh_record(db, raw_token)

    assert record is not None
    assert record.user_id == user.id
    assert record.token_hash != raw_token
    assert record.token_hash == hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()
    expiration = record.expires_at
    if expiration.tzinfo is None:
        expiration = expiration.replace(tzinfo=timezone.utc)
    assert expiration > datetime.now(timezone.utc)


def test_refresh_session_rotates_tokens(db, manager, user):
    old_token = manager.create_session(db, user.id)

    result = manager.refresh_session(db, old_token)

    db.expire_all()
    old_record = get_refresh_record(db, old_token)
    new_record = get_refresh_record(db, result["refresh_token"])

    assert result["access_token"]
    assert result["refresh_token"] != old_token
    assert result["token_type"] == "bearer"
    assert old_record is not None
    assert old_record.revoked_at is not None
    assert old_record.replaced_by_id == new_record.id
    assert new_record is not None
    assert new_record.revoked_at is None

    access_payload = security.decode_token(
        result["access_token"],
        expected_type="access",
    )
    refresh_payload = security.decode_token(
        result["refresh_token"],
        expected_type="refresh",
    )

    assert access_payload["sub"] == user.id
    assert refresh_payload["sub"] == user.id


def test_reusing_revoked_token_revokes_all_user_sessions(db, manager, user):
    first_token = manager.create_session(db, user.id)
    second_token = manager.create_session(db, user.id)

    rotated = manager.refresh_session(db, first_token)
    assert rotated["refresh_token"] != first_token

    with pytest.raises(RefreshTokenReuseError):
        manager.refresh_session(db, first_token)

    db.expire_all()
    records = db.scalars(
        select(RefreshToken).where(RefreshToken.user_id == user.id)
    ).all()

    assert len(records) == 3
    assert all(record.revoked_at is not None for record in records)


def test_logout_revokes_active_session(db, manager, user):
    raw_token = manager.create_session(db, user.id)

    result = manager.revoke_session(db, raw_token)

    db.expire_all()
    record = get_refresh_record(db, raw_token)

    assert result is True
    assert record is not None
    assert record.revoked_at is not None


def test_logout_is_idempotent(db, manager, user):
    raw_token = manager.create_session(db, user.id)

    assert manager.revoke_session(db, raw_token) is True
    assert manager.revoke_session(db, raw_token) is False


def test_invalid_token_is_rejected_during_refresh(db, manager):
    with pytest.raises(InvalidRefreshTokenError):
        manager.refresh_session(db, "invalid-refresh-token")


def test_invalid_token_does_not_break_logout(db, manager):
    assert manager.revoke_session(db, "invalid-refresh-token") is False


def test_refresh_rejects_inactive_account(db, manager, user):
    raw_token = manager.create_session(db, user.id)

    user.status = UserStatus.SUSPENDED
    db.commit()

    from app.domain.identity.exceptions import AccountNotActiveError

    with pytest.raises(AccountNotActiveError):
        manager.refresh_session(db, raw_token)

