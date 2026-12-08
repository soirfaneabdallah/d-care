
# Fichier : backend/tests/unit/test_patient_update.py

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app as fastapi_app

from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient

from app.api.v1.endpoints import patients as patients_endpoint


def test_authorized_professional_can_update_patient(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()

    try:
        user = User(
            email="update.patient@example.com",
            password_hash=hash_password("TestPassword123!"),
            first_name="Test",
            last_name="Professional",
            status=UserStatus.ACTIVE,
            is_email_verified=True,
        )
        db.add(user)
        db.flush()

        professional = Professional(
            user_id=user.id,
            professional_number="PRO-UPDATE-001",
            profession="GENERAL_PRACTITIONER",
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

        client = TestClient(fastapi_app)
        headers = {"Authorization": "Bearer test-access-token"}

        create_response = client.post(
            "/api/v1/patients",
            headers=headers,
            json={
                "medical_record_number": "PAT-UPDATE-001",
                "first_name": "Ali",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert create_response.status_code == 201, (
            f"Erreur création patient : "
            f"{create_response.status_code} - {create_response.text}"
        )
        patient_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/patients/{patient_id}",
            headers=headers,
            json={
                "medical_record_number": "PAT-UPDATE-001",
                "first_name": "Ahmed",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert update_response.status_code == 200
        
        assert update_response.json()["id"] == patient_id
        assert update_response.json()["medical_record_number"] == "PAT-UPDATE-001"
        assert update_response.json()["first_name"] == "Ahmed"

        db.expire_all()
        updated_patient = db.scalar(
            select(Patient).where(Patient.id == patient_id)
        )

        assert updated_patient is not None
        assert updated_patient.first_name == "Ahmed"
        assert updated_patient.medical_record_number == "PAT-UPDATE-001"

    finally:
        db.close()
        fastapi_app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

def test_other_professional_cannot_update_patient(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    db = TestingSessionLocal()

    try:
        user_a = User(
            email="professional.a@example.com",
            password_hash=hash_password("TestPassword123!"),
            first_name="Professional",
            last_name="A",
            status=UserStatus.ACTIVE,
            is_email_verified=True,
        )
        user_b = User(
            email="professional.b@example.com",
            password_hash=hash_password("TestPassword123!"),
            first_name="Professional",
            last_name="B",
            status=UserStatus.ACTIVE,
            is_email_verified=True,
        )

        db.add_all([user_a, user_b])
        db.flush()

        professional_a = Professional(
            user_id=user_a.id,
            professional_number="PRO-UPDATE-A",
            profession="GENERAL_PRACTITIONER",
            verification_status=ProfessionalStatus.ACTIVE,
        )
        professional_b = Professional(
            user_id=user_b.id,
            professional_number="PRO-UPDATE-B",
            profession="GENERAL_PRACTITIONER",
            verification_status=ProfessionalStatus.ACTIVE,
        )

        db.add_all([professional_a, professional_b])
        db.commit()

        user_a_id = user_a.id
        user_b_id = user_b.id

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": user_a_id,
                "type": "access",
            },
        )

        client = TestClient(fastapi_app)
        headers_a = {"Authorization": "Bearer token-a"}

        create_response = client.post(
            "/api/v1/patients",
            headers=headers_a,
            json={
                "medical_record_number": "PAT-UPDATE-OTHER",
                "first_name": "Ali",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert create_response.status_code == 201, create_response.text

        patient_id = create_response.json()["id"]

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": user_b_id,
                "type": "access",
            },
        )

        headers_b = {"Authorization": "Bearer token-b"}

        update_response = client.put(
            f"/api/v1/patients/{patient_id}",
            headers=headers_b,
            json={
                "medical_record_number": "PAT-UPDATE-OTHER",
                "first_name": "Nom modifié",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert update_response.status_code == 404

        db.expire_all()
        patient = db.scalar(
            select(Patient).where(Patient.id == patient_id)
        )

        assert patient is not None
        assert patient.first_name == "Ali"
        assert patient.medical_record_number == "PAT-UPDATE-OTHER"

    finally:
        db.close()
        fastapi_app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

# Fichier : backend/tests/unit/test_patient_update.py

def test_update_patient_rejects_duplicate_medical_record_number(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    db = TestingSessionLocal()

    try:
        user = User(
            email="professional.duplicate@example.com",
            password_hash=hash_password("TestPassword123!"),
            first_name="Professional",
            last_name="Duplicate",
            status=UserStatus.ACTIVE,
            is_email_verified=True,
        )

        db.add(user)
        db.flush()

        professional = Professional(
            user_id=user.id,
            professional_number="PRO-DUPLICATE-001",
            profession="GENERAL_PRACTITIONER",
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

        client = TestClient(fastapi_app)
        headers = {"Authorization": "Bearer test-access-token"}

        first_response = client.post(
            "/api/v1/patients",
            headers=headers,
            json={
                "medical_record_number": "PAT-DUPLICATE-001",
                "first_name": "Ali",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        second_response = client.post(
            "/api/v1/patients",
            headers=headers,
            json={
                "medical_record_number": "PAT-DUPLICATE-002",
                "first_name": "Ahmed",
                "last_name": "Abdallah",
                "sex": "M",
            },
        )

        assert first_response.status_code == 201, first_response.text
        assert second_response.status_code == 201, second_response.text

        first_patient_id = first_response.json()["id"]
        second_patient_id = second_response.json()["id"]

        update_response = client.put(
            f"/api/v1/patients/{first_patient_id}",
            headers=headers,
            json={
                "medical_record_number": "PAT-DUPLICATE-002",
                "first_name": "Ali modifié",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert update_response.status_code == 409

        db.expire_all()

        first_patient = db.get(Patient, first_patient_id)
        second_patient = db.get(Patient, second_patient_id)

        assert first_patient is not None
        assert second_patient is not None

        assert first_patient.medical_record_number == "PAT-DUPLICATE-001"
        assert first_patient.first_name == "Ali"

        assert second_patient.medical_record_number == "PAT-DUPLICATE-002"
        assert second_patient.first_name == "Ahmed"

    finally:
        db.close()
        fastapi_app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
