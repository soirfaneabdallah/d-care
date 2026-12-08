# Fichier : backend/tests/unit/test_patient_duplicate_number.py

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_ROOT))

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
from app.models.medical_record import MedicalRecord
from app.models.care_relationship import CareRelationship
from app.api.v1.endpoints import patients as patients_endpoint


def test_duplicate_medical_record_number_is_rejected(monkeypatch):

    # --------------------------------------------------
    # Base de données SQLite isolée
    # --------------------------------------------------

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
        # --------------------------------------------------
        # Création de l'utilisateur et du professionnel
        # --------------------------------------------------

        with TestingSessionLocal() as db:
            user = User(
                email="duplicate.patient.test@dcare.local",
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
                professional_number="TEST-DUPLICATE-001",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )

            db.add(professional)
            db.commit()

            user_id = user.id

        # --------------------------------------------------
        # Simulation d'un jeton d'accès valide
        # --------------------------------------------------

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": user_id,
                "type": "access",
            },
        )

        patient_data = {
            "medical_record_number": "TEST-DUPLICATE-001",
            "first_name": "Patient",
            "last_name": "Initial",
            "sex": "M",
        }

        # --------------------------------------------------
        # Première création : doit réussir
        # --------------------------------------------------

        with TestClient(fastapi_app) as client:

            first_response = client.post(
                "/api/v1/patients",
                headers={"Authorization": "Bearer test-token"},
                json=patient_data,
            )

            assert first_response.status_code == 201

            # --------------------------------------------------
            # Deuxième création avec le même numéro
            # --------------------------------------------------

            duplicate_data = {
                **patient_data,
                "first_name": "Patient",
                "last_name": "Duplicate",
            }

            second_response = client.post(
                "/api/v1/patients",
                headers={"Authorization": "Bearer test-token"},
                json=duplicate_data,
            )

        assert second_response.status_code == 409

        # --------------------------------------------------
        # Vérification de la persistance
        # --------------------------------------------------

        with TestingSessionLocal() as db:
            patient_count = db.scalar(
                select(func.count()).select_from(Patient)
            )

            record_count = db.scalar(
                select(func.count()).select_from(MedicalRecord)
            )

            relationship_count = db.scalar(
                select(func.count()).select_from(CareRelationship)
            )

            original_patient = db.scalar(
                select(Patient).where(
                    Patient.medical_record_number == "TEST-DUPLICATE-001"
                )
            )

        assert patient_count == 1
        assert record_count == 1
        assert relationship_count == 1

        assert original_patient is not None
        assert original_patient.last_name == "Initial"

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()
