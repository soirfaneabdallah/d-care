# Fichier : backend/tests/unit/test_patient_professional_status.py

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_ROOT))

import pytest

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

import app.models as models_package
from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app as fastapi_app
from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient
from app.api.v1.endpoints import patients as patients_endpoint


@pytest.mark.parametrize(
    "professional_status",
    [
        ProfessionalStatus.SUSPENDED,
        ProfessionalStatus.PENDING_VERIFICATION,
    ],
)
def test_inactive_professional_cannot_create_patient(
    monkeypatch,
    professional_status,
):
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
                email=f"professional.{professional_status.value}@dcare.local",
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
                professional_number=f"TEST-{professional_status.name}",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=professional_status,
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
            response = client.post(
                "/api/v1/patients",
                headers={"Authorization": "Bearer test-token"},
                json={
                    "medical_record_number": (
                        f"TEST-STATUS-{professional_status.name}"
                    ),
                    "first_name": "Patient",
                    "last_name": "Unauthorized",
                    "sex": "M",
                },
            )

        assert response.status_code == 403

        with TestingSessionLocal() as db:
            patient_count = db.scalar(
                select(func.count()).select_from(Patient)
            )

        assert patient_count == 0

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()
