# Fichier : backend/tests/unit/test_patient_read_authorization.py

from datetime import datetime, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app as fastapi_app

from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient
from app.models.care_relationship import (
    CareRelationship,
    CareRelationshipStatus,
    CareRelationshipType,
)
from app.api.v1.endpoints import patients as patients_endpoint


def test_patient_read_access_requires_active_care_relationship(monkeypatch):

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
        now = datetime.now(timezone.utc)

        with TestingSessionLocal() as db:
            # Deux utilisateurs professionnels
            user_a = User(
                email="professional.a.read@dcare.local",
                password_hash=hash_password("TestPassword123!"),
                first_name="Professional",
                last_name="A",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )

            user_b = User(
                email="professional.b.read@dcare.local",
                password_hash=hash_password("TestPassword123!"),
                first_name="Professional",
                last_name="B",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )

            db.add_all([user_a, user_b])
            db.flush()

            profession_enum = (
                Professional.__table__
                .columns["profession"]
                .type.enum_class
            )

            professional_a = Professional(
                user_id=user_a.id,
                professional_number="READ-PRO-001",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )

            professional_b = Professional(
                user_id=user_b.id,
                professional_number="READ-PRO-002",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )

            db.add_all([professional_a, professional_b])
            db.flush()

            # Trois patients
            patient_active = Patient(
                medical_record_number="READ-TEST-001",
                first_name="Patient",
                last_name="Active",
                sex="M",
            )

            patient_ended = Patient(
                medical_record_number="READ-TEST-002",
                first_name="Patient",
                last_name="Ended",
                sex="M",
            )

            patient_revoked = Patient(
                medical_record_number="READ-TEST-003",
                first_name="Patient",
                last_name="Revoked",
                sex="M",
            )

            db.add_all([
                patient_active,
                patient_ended,
                patient_revoked,
            ])
            db.flush()

            # Relation active
            relationship_active = CareRelationship(
                patient_id=patient_active.id,
                professional_id=professional_a.id,
                relationship_type=CareRelationshipType.CONSULTATION,
                status=CareRelationshipStatus.ACTIVE,
                starts_at=now,
                authorized_by_user_id=user_a.id,
                authorized_at=now,
            )

            # Relation terminée
            relationship_ended = CareRelationship(
                patient_id=patient_ended.id,
                professional_id=professional_a.id,
                relationship_type=CareRelationshipType.CONSULTATION,
                status=CareRelationshipStatus.ENDED,
                starts_at=now,
                authorized_by_user_id=user_a.id,
                authorized_at=now,
            )

            # Relation révoquée
            relationship_revoked = CareRelationship(
                patient_id=patient_revoked.id,
                professional_id=professional_a.id,
                relationship_type=CareRelationshipType.CONSULTATION,
                status=CareRelationshipStatus.REVOKED,
                starts_at=now,
                authorized_by_user_id=user_a.id,
                authorized_at=now,
            )

            db.add_all([
                relationship_active,
                relationship_ended,
                relationship_revoked,
            ])

            db.commit()

            patient_active_id = patient_active.id
            patient_ended_id = patient_ended.id
            patient_revoked_id = patient_revoked.id
            user_a_id = user_a.id
            user_b_id = user_b.id

        # L'utilisateur simulé peut être changé pendant le test.
        current_user = {"id": user_a_id}

        monkeypatch.setattr(
            patients_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": current_user["id"],
                "type": "access",
            },
        )

        with TestClient(fastapi_app) as client:

            headers = {
                "Authorization": "Bearer test-token",
            }

            # 1. Professionnel A : relation active => 200
            response_active = client.get(
                f"/api/v1/patients/{patient_active_id}",
                headers=headers,
            )

            assert response_active.status_code == 200
            assert response_active.json()["id"] == patient_active_id
            assert "no-store" in response_active.headers.get(
                "Cache-Control", ""
            ).lower()

            # 2. Professionnel B : aucune relation => 404
            current_user["id"] = user_b_id

            response_other_professional = client.get(
                f"/api/v1/patients/{patient_active_id}",
                headers=headers,
            )

            assert response_other_professional.status_code == 404

            # Retour au professionnel A
            current_user["id"] = user_a_id

            # 3. Relation terminée => 404
            response_ended = client.get(
                f"/api/v1/patients/{patient_ended_id}",
                headers=headers,
            )

            assert response_ended.status_code == 404

            # 4. Relation révoquée => 404
            response_revoked = client.get(
                f"/api/v1/patients/{patient_revoked_id}",
                headers=headers,
            )

            assert response_revoked.status_code == 404

            # 5. Patient inexistant => 404
            response_missing = client.get(
                "/api/v1/patients/00000000-0000-0000-0000-000000000000",
                headers=headers,
            )

            assert response_missing.status_code == 404

        # Vérification : les consultations n'ont modifié aucune donnée.
        with TestingSessionLocal() as db:
            patient_count = db.scalar(
                select(func.count()).select_from(Patient)
            )

            relationship_count = db.scalar(
                select(func.count()).select_from(CareRelationship)
            )

        assert patient_count == 3
        assert relationship_count == 3

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override

        Base.metadata.drop_all(bind=engine)
        engine.dispose()
