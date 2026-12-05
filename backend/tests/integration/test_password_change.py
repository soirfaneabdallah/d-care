# Fichier : backend/tests/integration/test_password_change.py

from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints.users import router
from app.core.database import Base, get_db
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserStatus
from app.models.refresh_token import RefreshToken
from app.services.refresh_token_service import RefreshTokenService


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
def app(db, monkeypatch):
    monkeypatch.setattr(
        "app.core.security.settings.secret_key",
        "dcare-test-secret-key-long-enough-for-tests-123456789",
    )

    application = FastAPI()
    application.include_router(router, prefix="/api/v1")

    def override_get_db():
        yield db

    application.dependency_overrides[get_db] = override_get_db

    return application


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def account(db):
    now = datetime.now(timezone.utc)
    user = User(
        id=str(uuid4()),
        email=f"{uuid4().hex}@example.com",
        first_name="Test",
        last_name="User",
        password_hash=hash_password("OldPassword123!"),
        status=UserStatus.ACTIVE,
        is_email_verified=True,
        is_totp_enabled=False,
        created_at=now,
        updated_at=now,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers(account):
    token = create_access_token(subject=account.id)
    return {"Authorization": f"Bearer {token}"}


def test_password_change_requires_authentication(client):
    response = client.post(
        "/api/v1/users/change-password",
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 401


def test_password_change_rejects_invalid_current_password(
    client,
    account,
    auth_headers,
):
    response = client.post(
        "/api/v1/users/change-password",
        headers=auth_headers,
        json={
            "current_password": "WrongPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 400
    assert verify_password(
        "OldPassword123!",
        account.password_hash,
    )


def test_password_change_rejects_same_password(
    client,
    auth_headers,
):
    response = client.post(
        "/api/v1/users/change-password",
        headers=auth_headers,
        json={
            "current_password": "OldPassword123!",
            "new_password": "OldPassword123!",
        },
    )

    assert response.status_code == 400


def test_password_change_updates_hash_and_revokes_sessions(
    client,
    db,
    account,
    auth_headers,
    monkeypatch,
):
    revoked = {}

    def fake_revoke_all(self, db_session, *, user_id, now):
        revoked["user_id"] = user_id
        revoked["now"] = now
        return 2

    monkeypatch.setattr(
        RefreshTokenService,
        "revoke_all_active_for_user",
        fake_revoke_all,
    )

    response = client.post(
        "/api/v1/users/change-password",
        headers=auth_headers,
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 200

    db.refresh(account)

    assert verify_password(
        "NewPassword123!",
        account.password_hash,
    )
    assert not verify_password(
        "OldPassword123!",
        account.password_hash,
    )
    assert revoked["user_id"] == account.id
    assert "no-store" in response.headers["cache-control"]


def test_password_change_rejects_inactive_account(
    client,
    db,
    account,
    auth_headers,
):
    account.status = UserStatus.SUSPENDED
    db.commit()

    response = client.post(
        "/api/v1/users/change-password",
        headers=auth_headers,
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 403

# Test de révocation réelle des sessions refresh en base.

def test_password_change_really_revokes_refresh_sessions(
    client,
    db,
    account,
    auth_headers,
):
    import hashlib

    now = datetime.now(timezone.utc)

    sessions = [
        RefreshToken(
            id=str(uuid4()),
            user_id=account.id,
            token_hash=hashlib.sha256(
                uuid4().hex.encode("utf-8")
            ).hexdigest(),
            expires_at=now.replace(year=now.year + 1),
            revoked_at=None,
            replaced_by_id=None,
            created_at=now,
        )
        for _ in range(2)
    ]

    db.add_all(sessions)
    db.commit()

    response = client.post(
        "/api/v1/users/change-password",
        headers=auth_headers,
        json={
            "current_password": "OldPassword123!",
            "new_password": "NewPassword123!",
        },
    )

    assert response.status_code == 200

    db.expire_all()

    stored_sessions = (
        db.query(RefreshToken)
        .filter(RefreshToken.user_id == account.id)
        .all()
    )

    assert len(stored_sessions) == 2
    assert all(
        session.revoked_at is not None
        for session in stored_sessions
    )
def test_password_change_rolls_back_if_session_revocation_fails(
    app,
    db,
    account,
    auth_headers,
    monkeypatch,
):
    from fastapi.testclient import TestClient
    from app.services.refresh_token_service import RefreshTokenService

    def fail_revocation(self, db_session, *, user_id, now):
        raise RuntimeError("Simulated revocation failure")

    monkeypatch.setattr(
        RefreshTokenService,
        "revoke_all_active_for_user",
        fail_revocation,
    )

    with TestClient(app, raise_server_exceptions=False) as failure_client:
        response = failure_client.post(
            "/api/v1/users/change-password",
            headers=auth_headers,
            json={
                "current_password": "OldPassword123!",
                "new_password": "NewPassword123!",
            },
        )

    assert response.status_code == 500

    # Vérifie que le changement de mot de passe a été annulé.
    db.expire_all()
    db.refresh(account)

    assert verify_password(
        "OldPassword123!",
        account.password_hash,
    )
    assert not verify_password(
        "NewPassword123!",
        account.password_hash,
    )
