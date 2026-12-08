# Fichier : backend/tests/unit/test_patient_validation.py

import pytest
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.main import app as fastapi_app
from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient
from app.api.v1.endpoints import patients as patients_endpoint


@pytest.fixture
def patient_client(monkeypatch):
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
                email="validation.test@dcare.local",
                password_hash="test-hash",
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
                professional_number="VALIDATION-001",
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
            yield client, TestingSessionLocal

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.mark.parametrize(
    "patient_data",
    [
        {
            "first_name": "Patient",
            "last_name": "Test",
            "sex": "M",
        },
        {
            "medical_record_number": "TEST-002",
            "last_name": "Test",
            "sex": "M",
        },
        {
            "medical_record_number": "TEST-003",
            "first_name": "Patient",
            "sex": "M",
        },
        {
            "medical_record_number": "N" * 51,
            "first_name": "Patient",
            "last_name": "Test",
            "sex": "M",
        },
        {
            "medical_record_number": "TEST-004",
            "first_name": "P" * 101,
            "last_name": "Test",
            "sex": "M",
        },
        {
            "medical_record_number": "TEST-005",
            "first_name": "Patient",
            "last_name": "N" * 101,
            "sex": "M",
        },
        {
            "medical_record_number": "TEST-006",
            "first_name": "Patient",
            "last_name": "Test",
            "sex": "S" * 31,
        },
    ],
)
def test_invalid_patient_data_returns_422(patient_client, patient_data):
    client, TestingSessionLocal = patient_client

    response = client.post(
        "/api/v1/patients",
        headers={"Authorization": "Bearer test-token"},
        json=patient_data,
    )

    assert response.status_code == 422

    with TestingSessionLocal() as db:
        patient_count = db.scalar(
            select(func.count()).select_from(Patient)
        )

    assert patient_count == 0
