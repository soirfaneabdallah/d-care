# Fichier : backend/tests/unit/test_patient_response_security.py

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app as fastapi_app
from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.api.v1.endpoints import patients as patients_endpoint


@pytest.fixture
def authorized_patient_client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    previous_override = fastapi_app.dependency_overrides.get(get_db)
    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestingSessionLocal() as db:
            user = User(
                email="response.security@dcare.local",
                password_hash=hash_password("TestPassword123!"),
                first_name="Test",
                last_name="Professional",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )
            db.add(user)
            db.flush()

            profession_enum = (
                Professional.__table__
                .columns["profession"]
                .type.enum_class
            )

            professional = Professional(
                user_id=user.id,
                professional_number="RESPONSE-SECURITY-001",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )
            db.add(professional)
            db.commit()

            user_id = user.id

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": user_id,
                "type": "access",
            },
        )

        with TestClient(fastapi_app) as client:
            yield client

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_patient_response_contains_expected_fields_and_no_sensitive_data(
    authorized_patient_client,
):
    client = authorized_patient_client

    response = client.post(
        "/api/v1/patients",
        headers={"Authorization": "Bearer test-token"},
        json={
            "medical_record_number": "RESPONSE-TEST-001",
            "first_name": "Patient",
            "last_name": "Security",
            "sex": "M",
        },
    )

    assert response.status_code == 201

    data = response.json()

    expected_fields = {
        "id",
        "medical_record_number",
        "first_name",
        "last_name",
        "date_of_birth",
        "sex",
        "phone_number",
        "address",
        "status",
        "is_active",
        "created_at",
        "updated_at",
    }

    assert expected_fields.issubset(data.keys())

    forbidden_fields = {
        "password",
        "password_hash",
        "access_token",
        "refresh_token",
        "totp_secret",
        "user_id",
    }

    assert forbidden_fields.isdisjoint(data.keys())

    assert data["medical_record_number"] == "RESPONSE-TEST-001"
    assert data["first_name"] == "Patient"
    assert data["last_name"] == "Security"


def test_patient_response_has_no_store_cache_header(
    authorized_patient_client,
):
    response = authorized_patient_client.post(
        "/api/v1/patients",
        headers={"Authorization": "Bearer test-token"},
        json={
            "medical_record_number": "RESPONSE-TEST-002",
            "first_name": "Patient",
            "last_name": "Cache",
            "sex": "M",
        },
    )

    assert response.status_code == 201

    cache_control = response.headers.get("Cache-Control", "")

    assert "no-store" in cache_control.lower()
    assert "private" in cache_control.lower()
