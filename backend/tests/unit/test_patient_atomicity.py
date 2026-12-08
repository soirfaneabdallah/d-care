
# Fichier : backend/tests/unit/test_patient_atomicity.py

import sys
from pathlib import Path

# Ajouter la racine backend au chemin Python
BACKEND_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import create_engine, event, select, func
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


def test_patient_creation_is_atomic():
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

    failure_triggered = False

    def simulate_failure(mapper, connection, target):
        nonlocal failure_triggered
        failure_triggered = True
        raise RuntimeError(
            "Échec volontaire lors de la création de la relation de soins."
        )

    original_decode_token = patients_endpoint.decode_token
    event_registered = False

    try:
        with TestingSessionLocal() as db:
            user = User(
                email="atomicity.test@dcare.local",
                password_hash=hash_password("TestPassword123!"),
                first_name="Test",
                last_name="Atomicity",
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
                professional_number="TEST-ATOMIC-001",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )

            db.add(professional)
            db.commit()
            user_id = user.id

        patients_endpoint.decode_token = (
            lambda token, *args, **kwargs: {
                "sub": user_id,
                "type": "access",
            }
        )

        event.listen(
            CareRelationship,
            "before_insert",
            simulate_failure,
        )
        event_registered = True

        caught_exception = None
        response = None

        try:
            with TestClient(
                fastapi_app,
                raise_server_exceptions=True,
            ) as client:
                response = client.post(
                    "/api/v1/patients",
                    headers={"Authorization": "Bearer test-token"},
                    json={
                        "medical_record_number": "TEST-ATOMIC-001",
                        "first_name": "Patient",
                        "last_name": "Atomicity",
                        "sex": "M",
                    },
                )

        except Exception as exc:
            caught_exception = exc

        print("\n========== RÉPONSE DE LA REQUÊTE ==========")

        if response is not None:
            print("Statut HTTP :", response.status_code)
            print("Contenu :", response.text)

        if caught_exception is not None:
            print("Exception :", type(caught_exception).__name__)
            print("Message :", str(caught_exception))

        with TestingSessionLocal() as check_db:
            patient_count = check_db.scalar(
                select(func.count()).select_from(Patient)
            )
            record_count = check_db.scalar(
                select(func.count()).select_from(MedicalRecord)
            )
            relationship_count = check_db.scalar(
                select(func.count()).select_from(CareRelationship)
            )

        print("\n========== RÉSULTAT DU TEST ==========")
        print("Échec simulé déclenché :", failure_triggered)
        print("Patients persistés :", patient_count)
        print("Dossiers médicaux persistés :", record_count)
        print("Relations de soins persistées :", relationship_count)

        assert failure_triggered, "La simulation n'a pas été déclenchée."
        assert isinstance(caught_exception, RuntimeError)
        assert "Échec volontaire" in str(caught_exception)
        assert patient_count == 0
        assert record_count == 0
        assert relationship_count == 0

        print("\nTEST D'ATOMICITÉ RÉUSSI.")

    finally:
        patients_endpoint.decode_token = original_decode_token

        if event_registered:
            event.remove(
                CareRelationship,
                "before_insert",
                simulate_failure,
            )

        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()
