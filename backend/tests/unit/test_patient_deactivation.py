
# Fichier : backend/tests/unit/test_patient_deactivation.py

from pathlib import Path
import sys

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
from app.models.medical_record import MedicalRecord
from app.models.care_relationship import CareRelationship

from app.api.v1.endpoints import patients as patients_endpoint


def test_authorized_professional_can_end_own_care_relationship(monkeypatch):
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
            email="deactivation@example.com",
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
            professional_number="PRO-DEACTIVATION-001",
            profession="GENERAL_PRACTITIONER",
            verification_status=ProfessionalStatus.ACTIVE,
        )

        db.add(professional)
        db.commit()

        user_id = user.id
        professional_id = professional.id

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
                "medical_record_number": "PAT-DEACTIVATION-001",
                "first_name": "Ali",
                "last_name": "Mohamed",
                "sex": "M",
            },
        )

        assert create_response.status_code == 201, create_response.text

        patient_id = create_response.json()["id"]

        medical_record = db.scalar(
            select(MedicalRecord).where(
                MedicalRecord.patient_id == patient_id
            )
        )

        relationship = db.scalar(
            select(CareRelationship).where(
                CareRelationship.patient_id == patient_id,
                CareRelationship.professional_id == professional_id,
            )
        )

        assert medical_record is not None
        assert relationship is not None

        medical_record_id = medical_record.id
        relationship_id = relationship.id

        end_response = client.patch(
            f"/api/v1/patients/{patient_id}/care-relationship/end",
            headers=headers,
        )

        assert end_response.status_code == 200, end_response.text

        db.expire_all()

        patient = db.get(Patient, patient_id)
        medical_record = db.get(MedicalRecord, medical_record_id)
        relationship = db.get(CareRelationship, relationship_id)

        # Le patient reste actif.
        assert patient is not None
        assert patient.is_active is True
        assert patient.medical_record_number == "PAT-DEACTIVATION-001"

        # Le dossier médical est conservé.
        assert medical_record is not None
        assert medical_record.patient_id == patient_id

        # Seule la relation du professionnel est terminée.
        assert relationship is not None
        assert relationship.status.value == "ended"
        assert relationship.ends_at is not None

        # Une deuxième tentative ne doit pas terminer une relation déjà close.
        second_response = client.patch(
            f"/api/v1/patients/{patient_id}/care-relationship/end",
            headers=headers,
        )

        assert second_response.status_code in (404, 409)

    finally:
        db.close()
        fastapi_app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
