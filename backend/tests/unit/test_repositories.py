
# Fichier : backend/tests/unit/test_repositories.py

from datetime import datetime, timedelta, timezone

import pytest
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base

from app.models.user import User
from app.models.patient import Patient
from app.models.organization import Organization, OrganizationType
from app.models.professional import Professional, ProfessionalType
from app.models.appointment import Appointment, AppointmentType, AppointmentStatus
from app.models.consultation import Consultation, ConsultationStatus
from app.models.medical_record import MedicalRecord

from app.repositories.base import BaseRepository
from app.repositories.user_repository import UserRepository
from app.repositories.patient_repository import PatientRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.professional_repository import ProfessionalRepository
from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.consultation_repository import ConsultationRepository
from app.repositories.medical_record_repository import MedicalRecordRepository


# ============================================================
# Base de données de test
# ============================================================

@pytest.fixture
def db() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def user(db: Session) -> User:
    obj = User(
        email="test@example.com",
        first_name="Test",
        last_name="User",
    )
    db.add(obj)
    db.flush()
    return obj


@pytest.fixture
def patient(db: Session) -> Patient:
    obj = Patient(
        medical_record_number="MRN-TEST-001",
        first_name="Patient",
        last_name="Test",
    )
    db.add(obj)
    db.flush()
    return obj


@pytest.fixture
def organization(db: Session) -> Organization:
    obj = Organization(
        name="Centre médical de test",
        organization_type=OrganizationType.MEDICAL_CLINIC,
    )
    db.add(obj)
    db.flush()
    return obj


@pytest.fixture
def professional(db: Session, user: User) -> Professional:
    obj = Professional(
        user_id=user.id,
        professional_number="PRO-TEST-001",
        profession=ProfessionalType.GENERAL_PRACTITIONER,
    )
    db.add(obj)
    db.flush()
    return obj


@pytest.fixture
def medical_record(
    db: Session,
    patient: Patient,
    user: User,
) -> MedicalRecord:
    obj = MedicalRecord(
        patient_id=patient.id,
        record_number="REC-TEST-001",
        opened_by_user_id=user.id,
    )
    db.add(obj)
    db.flush()
    return obj


# ============================================================
# BaseRepository
# ============================================================

class TestBaseRepository:

    def test_get_by_id(self, db: Session, user: User):
        repository = BaseRepository(User)

        result = repository.get_by_id(db, user.id)

        assert result is not None
        assert result.id == user.id

    def test_get_by_id_returns_none_for_unknown_id(self, db: Session):
        repository = BaseRepository(User)

        result = repository.get_by_id(db, "unknown-id")

        assert result is None

    def test_get_multi(self, db: Session):
        repository = BaseRepository(User)

        db.add_all([
            User(
                email="user1@example.com",
                first_name="User",
                last_name="One",
            ),
            User(
                email="user2@example.com",
                first_name="User",
                last_name="Two",
            ),
        ])
        db.flush()

        result = repository.get_multi(db)

        assert len(result) == 2

    def test_get_multi_with_pagination(self, db: Session):
        repository = BaseRepository(User)

        db.add_all([
            User(
                email="user1@example.com",
                first_name="User",
                last_name="One",
            ),
            User(
                email="user2@example.com",
                first_name="User",
                last_name="Two",
            ),
            User(
                email="user3@example.com",
                first_name="User",
                last_name="Three",
            ),
        ])
        db.flush()

        result = repository.get_multi(db, skip=1, limit=1)

        assert len(result) == 1

    def test_get_multi_rejects_negative_skip(self, db: Session):
        repository = BaseRepository(User)

        with pytest.raises(ValueError):
            repository.get_multi(db, skip=-1)

    def test_get_multi_rejects_invalid_limit(self, db: Session):
        repository = BaseRepository(User)

        with pytest.raises(ValueError):
            repository.get_multi(db, limit=0)

    def test_count(self, db: Session):
        repository = BaseRepository(User)

        db.add_all([
            User(
                email="user1@example.com",
                first_name="User",
                last_name="One",
            ),
            User(
                email="user2@example.com",
                first_name="User",
                last_name="Two",
            ),
        ])
        db.flush()

        assert repository.count(db) == 2

    def test_count_empty_table(self, db: Session):
        repository = BaseRepository(User)

        assert repository.count(db) == 0

    def test_create_with_dictionary(self, db: Session):
        repository = BaseRepository(User)

        result = repository.create(
            db,
            obj_in={
                "email": "created@example.com",
                "first_name": "Created",
                "last_name": "User",
            },
        )

        assert result.id is not None
        assert result.email == "created@example.com"

    def test_create_with_pydantic_schema(self, db: Session):
        class UserInput(BaseModel):
            email: str
            first_name: str
            last_name: str

        repository = BaseRepository(User)

        schema = UserInput(
            email="schema@example.com",
            first_name="Schema",
            last_name="User",
        )

        result = repository.create(db, obj_in=schema)

        assert result.id is not None
        assert result.email == "schema@example.com"

    def test_update(self, db: Session, user: User):
        repository = BaseRepository(User)

        result = repository.update(
            db,
            db_obj=user,
            obj_in={"first_name": "Updated"},
        )

        assert result.first_name == "Updated"
        assert result.email == user.email

    def test_delete(self, db: Session, user: User):
        repository = BaseRepository(User)

        result = repository.delete(db, db_obj=user)

        assert result.id == user.id
        assert db.get(User, user.id) is None


# ============================================================
# UserRepository
# ============================================================

class TestUserRepository:

    def test_get_by_id(self, db: Session, user: User):
        repository = UserRepository()

        result = repository.get_by_id(db, user.id)

        assert result is not None
        assert result.email == user.email

    def test_get_by_email(self, db: Session, user: User):
        repository = UserRepository()

        result = repository.get_by_email(db, user.email)

        assert result is not None
        assert result.id == user.id

    def test_get_by_email_returns_none_for_unknown_email(
        self,
        db: Session,
    ):
        repository = UserRepository()

        result = repository.get_by_email(
            db,
            "unknown@example.com",
        )

        assert result is None

    def test_email_exists(self, db: Session, user: User):
        repository = UserRepository()

        assert repository.email_exists(db, user.email) is True

    def test_email_does_not_exist(self, db: Session):
        repository = UserRepository()

        assert repository.email_exists(
            db,
            "unknown@example.com",
        ) is False


# ============================================================
# PatientRepository
# ============================================================

class TestPatientRepository:

    def test_get_by_id(self, db: Session, patient: Patient):
        repository = PatientRepository()

        result = repository.get_by_id(db, patient.id)

        assert result is not None
        assert result.id == patient.id

    def test_get_by_medical_record_number(
        self,
        db: Session,
        patient: Patient,
    ):
        repository = PatientRepository()

        result = repository.get_by_medical_record_number(
            db,
            patient.medical_record_number,
        )

        assert result is not None
        assert result.id == patient.id

    def test_get_by_medical_record_number_returns_none(
        self,
        db: Session,
    ):
        repository = PatientRepository()

        result = repository.get_by_medical_record_number(
            db,
            "UNKNOWN-MRN",
        )

        assert result is None


# ============================================================
# OrganizationRepository
# ============================================================

class TestOrganizationRepository:

    def test_get_by_id(
        self,
        db: Session,
        organization: Organization,
    ):
        repository = OrganizationRepository()

        result = repository.get_by_id(db, organization.id)

        assert result is not None
        assert result.id == organization.id

    def test_get_by_name(
        self,
        db: Session,
        organization: Organization,
    ):
        repository = OrganizationRepository()

        result = repository.get_by_name(
            db,
            organization.name,
        )

        assert len(result) == 1
        assert result[0].id == organization.id

    def test_get_by_registration_number(self, db: Session):
        repository = OrganizationRepository()

        organization = Organization(
            name="Organisation avec numéro",
            organization_type=OrganizationType.HOSPITAL,
            registration_number="ORG-TEST-001",
        )
        db.add(organization)
        db.flush()

        result = repository.get_by_registration_number(
            db,
            "ORG-TEST-001",
        )

        assert result is not None
        assert result.id == organization.id

    def test_registration_number_exists(self, db: Session):
        repository = OrganizationRepository()

        organization = Organization(
            name="Organisation enregistrée",
            organization_type=OrganizationType.HEALTH_CENTER,
            registration_number="ORG-TEST-002",
        )
        db.add(organization)
        db.flush()

        assert repository.registration_number_exists(
            db,
            "ORG-TEST-002",
        ) is True

    def test_registration_number_does_not_exist(self, db: Session):
        repository = OrganizationRepository()

        assert repository.registration_number_exists(
            db,
            "UNKNOWN-ORG",
        ) is False


# ============================================================
# ProfessionalRepository
# ============================================================

class TestProfessionalRepository:

    def test_get_by_id(
        self,
        db: Session,
        professional: Professional,
    ):
        repository = ProfessionalRepository()

        result = repository.get_by_id(db, professional.id)

        assert result is not None
        assert result.id == professional.id

    def test_get_by_user_id(
        self,
        db: Session,
        professional: Professional,
        user: User,
    ):
        repository = ProfessionalRepository()

        result = repository.get_by_user_id(db, user.id)

        assert result is not None
        assert result.id == professional.id

    def test_get_by_professional_number(
        self,
        db: Session,
        professional: Professional,
    ):
        repository = ProfessionalRepository()

        result = repository.get_by_professional_number(
            db,
            professional.professional_number,
        )

        assert result is not None
        assert result.id == professional.id

    def test_professional_number_exists(
        self,
        db: Session,
        professional: Professional,
    ):
        repository = ProfessionalRepository()

        assert repository.professional_number_exists(
            db,
            professional.professional_number,
        ) is True

    def test_professional_number_does_not_exist(self, db: Session):
        repository = ProfessionalRepository()

        assert repository.professional_number_exists(
            db,
            "UNKNOWN-PRO",
        ) is False


# ============================================================
# AppointmentRepository
# ============================================================

class TestAppointmentRepository:

    def test_create_appointment(
        self,
        db: Session,
        patient: Patient,
        professional: Professional,
        user: User,
    ):
        repository = AppointmentRepository()

        start = datetime.now(timezone.utc) + timedelta(days=1)
        end = start + timedelta(minutes=30)

        appointment = repository.create(
            db,
            obj_in={
                "patient_id": patient.id,
                "professional_id": professional.id,
                "appointment_type": AppointmentType.IN_PERSON,
                "status": AppointmentStatus.REQUESTED,
                "scheduled_start": start,
                "scheduled_end": end,
                "created_by_user_id": user.id,
            },
        )

        assert appointment.id is not None
        assert appointment.patient_id == patient.id
        assert appointment.professional_id == professional.id

    def test_get_appointment_by_id(
        self,
        db: Session,
        patient: Patient,
        professional: Professional,
        user: User,
    ):
        repository = AppointmentRepository()

        start = datetime.now(timezone.utc) + timedelta(days=1)

        appointment = Appointment(
            patient_id=patient.id,
            professional_id=professional.id,
            appointment_type=AppointmentType.IN_PERSON,
            status=AppointmentStatus.REQUESTED,
            scheduled_start=start,
            scheduled_end=start + timedelta(minutes=30),
            created_by_user_id=user.id,
        )
        db.add(appointment)
        db.flush()

        result = repository.get_by_id(db, appointment.id)

        assert result is not None
        assert result.id == appointment.id


# ============================================================
# ConsultationRepository
# ============================================================

class TestConsultationRepository:

    def test_create_consultation(
        self,
        db: Session,
        patient: Patient,
        professional: Professional,
        user: User,
    ):
        repository = ConsultationRepository()

        consultation = repository.create(
            db,
            obj_in={
                "patient_id": patient.id,
                "professional_id": professional.id,
                "status": ConsultationStatus.IN_PROGRESS,
                "started_at": datetime.now(timezone.utc),
                "created_by_user_id": user.id,
            },
        )

        assert consultation.id is not None
        assert consultation.patient_id == patient.id
        assert consultation.professional_id == professional.id

    def test_get_consultation_by_id(
        self,
        db: Session,
        patient: Patient,
        professional: Professional,
        user: User,
    ):
        repository = ConsultationRepository()

        consultation = Consultation(
            patient_id=patient.id,
            professional_id=professional.id,
            status=ConsultationStatus.IN_PROGRESS,
            started_at=datetime.now(timezone.utc),
            created_by_user_id=user.id,
        )
        db.add(consultation)
        db.flush()

        result = repository.get_by_id(db, consultation.id)

        assert result is not None
        assert result.id == consultation.id


# ============================================================
# MedicalRecordRepository
# ============================================================

class TestMedicalRecordRepository:

    def test_get_by_id(
        self,
        db: Session,
        medical_record: MedicalRecord,
    ):
        repository = MedicalRecordRepository()

        result = repository.get_by_id(db, medical_record.id)

        assert result is not None
        assert result.id == medical_record.id

    def test_get_by_patient_id(
        self,
        db: Session,
        medical_record: MedicalRecord,
        patient: Patient,
    ):
        repository = MedicalRecordRepository()

        result = repository.get_by_patient(db, patient.id)

        assert result is not None
        assert result.id == medical_record.id

    def test_get_by_record_number(
        self,
        db: Session,
        medical_record: MedicalRecord,
    ):
        repository = MedicalRecordRepository()

        result = repository.get_by_record_number(
            db,
            medical_record.record_number,
        )

        assert result is not None
        assert result.id == medical_record.id
