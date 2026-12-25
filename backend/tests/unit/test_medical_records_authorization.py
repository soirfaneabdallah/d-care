# ============================================================
# Fichier : backend/tests/unit/test_medical_records_authorization.py
# Description : Tests d'accès aux dossiers médicaux
# ============================================================

from datetime import datetime, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app as fastapi_app
from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient
from app.models.medical_record import MedicalRecord, MedicalRecordStatus
from app.models.care_relationship import (
    CareRelationship,
    CareRelationshipStatus,
    CareRelationshipType,
)
from app.api.v1.endpoints import medical_records as medical_records_endpoint


def test_medical_record_endpoints_enforce_active_care_relationship(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    previous_override = fastapi_app.dependency_overrides.get(get_db)
    fastapi_app.dependency_overrides[get_db] = override_get_db

    try:
        now = datetime.now(timezone.utc)

        with testing_session() as db:
            user_a = User(
                email="medical.records.a@dcare.local",
                first_name="Doctor",
                last_name="Alpha",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )
            user_b = User(
                email="medical.records.b@dcare.local",
                first_name="Doctor",
                last_name="Beta",
                status=UserStatus.ACTIVE,
                is_email_verified=True,
            )
            db.add_all([user_a, user_b])
            db.flush()

            profession_enum = (
                Professional.__table__.columns["profession"].type.enum_class
            )
            professional_a = Professional(
                user_id=user_a.id,
                professional_number="MED-RECORD-PRO-001",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )
            professional_b = Professional(
                user_id=user_b.id,
                professional_number="MED-RECORD-PRO-002",
                profession=profession_enum.GENERAL_PRACTITIONER,
                verification_status=ProfessionalStatus.ACTIVE,
            )
            db.add_all([professional_a, professional_b])
            db.flush()

            patient_active = Patient(
                medical_record_number="MED-PAT-001",
                first_name="Amina",
                last_name="Active",
            )
            patient_ended = Patient(
                medical_record_number="MED-PAT-002",
                first_name="Youssouf",
                last_name="Ended",
            )
            patient_revoked = Patient(
                medical_record_number="MED-PAT-003",
                first_name="Salima",
                last_name="Revoked",
            )
            db.add_all([patient_active, patient_ended, patient_revoked])
            db.flush()

            record_active = MedicalRecord(
                patient_id=patient_active.id,
                record_number="DCARE-MED-0001",
                status=MedicalRecordStatus.ACTIVE,
                opened_by_user_id=user_a.id,
                opened_at=now,
            )
            record_ended = MedicalRecord(
                patient_id=patient_ended.id,
                record_number="DCARE-MED-0002",
                status=MedicalRecordStatus.ACTIVE,
                opened_by_user_id=user_a.id,
                opened_at=now,
            )
            record_revoked = MedicalRecord(
                patient_id=patient_revoked.id,
                record_number="DCARE-MED-0003",
                status=MedicalRecordStatus.ACTIVE,
                opened_by_user_id=user_a.id,
                opened_at=now,
            )
            db.add_all([record_active, record_ended, record_revoked])
            db.flush()

            relationships = [
                CareRelationship(
                    patient_id=patient_active.id,
                    professional_id=professional_a.id,
                    relationship_type=CareRelationshipType.CONSULTATION,
                    status=CareRelationshipStatus.ACTIVE,
                    starts_at=now,
                    authorized_by_user_id=user_a.id,
                    authorized_at=now,
                ),
                CareRelationship(
                    patient_id=patient_ended.id,
                    professional_id=professional_a.id,
                    relationship_type=CareRelationshipType.CONSULTATION,
                    status=CareRelationshipStatus.ENDED,
                    starts_at=now,
                    authorized_by_user_id=user_a.id,
                    authorized_at=now,
                ),
                CareRelationship(
                    patient_id=patient_revoked.id,
                    professional_id=professional_a.id,
                    relationship_type=CareRelationshipType.CONSULTATION,
                    status=CareRelationshipStatus.REVOKED,
                    starts_at=now,
                    authorized_by_user_id=user_a.id,
                    authorized_at=now,
                ),
            ]
            db.add_all(relationships)
            db.commit()

            user_a_id = user_a.id
            user_b_id = user_b.id
            active_patient_id = patient_active.id
            active_record_id = record_active.id
            ended_record_id = record_ended.id
            revoked_record_id = record_revoked.id

        current_user = {"id": user_a_id}
        monkeypatch.setattr(
            medical_records_endpoint,
            "decode_token",
            lambda token, *args, **kwargs: {
                "sub": current_user["id"],
                "type": "access",
            },
        )

        headers = {"Authorization": "Bearer test-token"}

        with TestClient(fastapi_app) as client:
            # Un dossier accessible est consultable par identifiant.
            response = client.get(
                f"/api/v1/medical-records/{active_record_id}",
                headers=headers,
            )
            assert response.status_code == 200
            payload = response.json()
            assert payload["id"] == active_record_id
            assert payload["patient_id"] == active_patient_id
            assert payload["record_number"] == "DCARE-MED-0001"
            assert "first_name" not in payload
            assert "address" not in payload
            assert "no-store" in response.headers["cache-control"].lower()
            assert "no-cache" in response.headers["cache-control"].lower()
            assert response.headers["pragma"].lower() == "no-cache"
            assert response.headers["expires"] == "0"

            # Les deux routes de recherche appliquent la même autorisation.
            by_patient = client.get(
                f"/api/v1/medical-records/patient/{active_patient_id}",
                headers=headers,
            )
            assert by_patient.status_code == 200
            assert by_patient.json()["id"] == active_record_id

            by_number = client.get(
                "/api/v1/medical-records/number/DCARE-MED-0001",
                headers=headers,
            )
            assert by_number.status_code == 200
            assert by_number.json()["id"] == active_record_id

            # La liste ne contient que les dossiers du professionnel connecté.
            listing = client.get(
                "/api/v1/medical-records",
                headers=headers,
            )
            assert listing.status_code == 200
            assert [item["id"] for item in listing.json()] == [
                active_record_id
            ]

            search = client.get(
                "/api/v1/medical-records?q=Amina",
                headers=headers,
            )
            assert search.status_code == 200
            assert [item["id"] for item in search.json()] == [
                active_record_id
            ]

            # Un autre professionnel sans relation ne peut pas lire le dossier.
            current_user["id"] = user_b_id
            forbidden_by_scope = client.get(
                f"/api/v1/medical-records/{active_record_id}",
                headers=headers,
            )
            assert forbidden_by_scope.status_code == 404

            # Retour au professionnel A : relations terminées/révoquées refusées.
            current_user["id"] = user_a_id
            ended = client.get(
                f"/api/v1/medical-records/{ended_record_id}",
                headers=headers,
            )
            revoked = client.get(
                f"/api/v1/medical-records/{revoked_record_id}",
                headers=headers,
            )
            assert ended.status_code == 404
            assert revoked.status_code == 404

            # Les routes de recherche ne divulguent pas l'existence du dossier.
            ended_by_number = client.get(
                "/api/v1/medical-records/number/DCARE-MED-0002",
                headers=headers,
            )
            assert ended_by_number.status_code == 404

            missing_auth = client.get(
                f"/api/v1/medical-records/{active_record_id}"
            )
            assert missing_auth.status_code == 401

        # Les endpoints de lecture ne modifient ni les dossiers ni les relations.
        with testing_session() as db:
            record_count = db.scalar(
                select(func.count()).select_from(MedicalRecord)
            )
            relationship_count = db.scalar(
                select(func.count()).select_from(CareRelationship)
            )
        assert record_count == 3
        assert relationship_count == 3

    finally:
        if previous_override is None:
            fastapi_app.dependency_overrides.pop(get_db, None)
        else:
            fastapi_app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
