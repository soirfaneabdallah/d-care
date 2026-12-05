
# Fichier : backend/tests/integration/test_password_change.py

@'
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

    def fake_revoke_all(db_session, *, user_id, now):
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
'@ | Set-Content -Encoding UTF8 .\tests\integration\test_password_change.py
