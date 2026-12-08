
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
from app.models.patient import Patient
from app.api.v1.endpoints import patients as patients_endpoint


def test_user_without_professional_cannot_create_patient(monkeypatch):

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
        # Création d'un utilisateur actif et vérifié,
        # mais sans profil professionnel.

        with TestingSessionLocal() as db:
            user = User(
                email="patient.authorization.test@dcare.local",
                password_hash=hash_password("TestPassword123!"),
                first_name="Test",
                last_name="Authorization",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )

            db.add(user)
            db.commit()
            user_id = user.id

        # Simulation d'un jeton d'accès valide.

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": user_id,
                "type": "access",
            },
        )

        # Tentative de création d'un patient.

        with TestClient(fastapi_app) as client:
            response = client.post(
                "/api/v1/patients",
                headers={
                    "Authorization": "Bearer test-token",
                },
                json={
                    "medical_record_number": "TEST-AUTH-001",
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
