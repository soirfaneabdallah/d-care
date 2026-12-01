
# Fichier : backend/tests/unit/test_services.py

from unittest.mock import MagicMock

import pytest
from pydantic import BaseModel

from app.services.base_service import BaseService
from app.services.user_service import UserService
from app.services.organization_service import OrganizationService
from app.services.professional_service import ProfessionalService
from app.services.patient_service import PatientService
from app.services.appointment_service import AppointmentService
from app.services.consultation_service import ConsultationService
from app.services.medical_record_service import MedicalRecordService


# ============================================================
# Fixtures communes
# ============================================================

@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def repository():
    return MagicMock()


@pytest.fixture
def sample_object():
    return MagicMock()


class SampleSchema(BaseModel):
    name: str


# ============================================================
# BaseService
# ============================================================

class TestBaseService:

    @pytest.fixture
    def service(self, repository):
        return BaseService(repository)

    def test_get_by_id(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_id.return_value = expected

        result = service.get_by_id(db, "123")

        repository.get_by_id.assert_called_once_with(db, "123")
        assert result is expected

    def test_get_multi(self, service, repository, db):
        expected = [MagicMock(), MagicMock()]
        repository.get_multi.return_value = expected

        result = service.get_multi(db, skip=10, limit=20)

        repository.get_multi.assert_called_once_with(
            db,
            skip=10,
            limit=20,
        )
        assert result == expected

    def test_count(self, service, repository, db):
        repository.count.return_value = 5

        result = service.count(db)

        repository.count.assert_called_once_with(db)
        assert result == 5

    def test_create_with_dict(self, service, repository, db):
        data = {"name": "Test"}
        expected = MagicMock()
        repository.create.return_value = expected

        result = service.create(db, obj_in=data)

        repository.create.assert_called_once_with(
            db,
            obj_in=data,
        )
        assert result is expected

    def test_create_with_pydantic_schema(self, service, repository, db):
        data = SampleSchema(name="Test")
        expected = MagicMock()
        repository.create.return_value = expected

        result = service.create(db, obj_in=data)

        repository.create.assert_called_once_with(
            db,
            obj_in=data,
        )
        assert result is expected

    def test_update(self, service, repository, db, sample_object):
        data = {"name": "Updated"}
        expected = MagicMock()
        repository.update.return_value = expected

        result = service.update(
            db,
            db_obj=sample_object,
            obj_in=data,
        )

        repository.update.assert_called_once_with(
            db,
            db_obj=sample_object,
            obj_in=data,
        )
        assert result is expected

    def test_delete(self, service, repository, db, sample_object):
        repository.delete.return_value = sample_object

        result = service.delete(db, db_obj=sample_object)

        repository.delete.assert_called_once_with(
            db,
            db_obj=sample_object,
        )
        assert result is sample_object


# ============================================================
# UserService
# ============================================================

class TestUserService:

    @pytest.fixture
    def service(self, repository):
        instance = UserService()
        instance.repository = repository
        return instance

    def test_get_by_email(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_email.return_value = expected

        result = service.get_by_email(db, "test@example.com")

        repository.get_by_email.assert_called_once_with(
            db,
            "test@example.com",
        )
        assert result is expected

    def test_email_exists(self, service, repository, db):
        repository.email_exists.return_value = True

        result = service.email_exists(db, "test@example.com")

        repository.email_exists.assert_called_once_with(
            db,
            "test@example.com",
        )
        assert result is True


# ============================================================
# OrganizationService
# ============================================================

class TestOrganizationService:

    @pytest.fixture
    def service(self, repository):
        instance = OrganizationService()
        instance.repository = repository
        return instance

    def test_get_by_name(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_name.return_value = expected

        result = service.get_by_name(db, "Centre médical")

        repository.get_by_name.assert_called_once_with(
            db,
            "Centre médical",
        )
        assert result is expected

    def test_get_by_registration_number(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_registration_number.return_value = expected

        result = service.get_by_registration_number(db, "ORG-001")

        repository.get_by_registration_number.assert_called_once_with(
            db,
            "ORG-001",
        )
        assert result is expected

    def test_registration_number_exists(self, service, repository, db):
        repository.registration_number_exists.return_value = True

        result = service.registration_number_exists(db, "ORG-001")

        repository.registration_number_exists.assert_called_once_with(
            db,
            "ORG-001",
        )
        assert result is True


# ============================================================
# ProfessionalService
# ============================================================

class TestProfessionalService:

    @pytest.fixture
    def service(self, repository):
        instance = ProfessionalService()
        instance.repository = repository
        return instance

    def test_get_by_user_id(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_user_id.return_value = expected

        result = service.get_by_user_id(db, "user-001")

        repository.get_by_user_id.assert_called_once_with(
            db,
            "user-001",
        )
        assert result is expected

    def test_get_by_professional_number(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_professional_number.return_value = expected

        result = service.get_by_professional_number(db, "PRO-001")

        repository.get_by_professional_number.assert_called_once_with(
            db,
            "PRO-001",
        )
        assert result is expected

    def test_professional_number_exists(self, service, repository, db):
        repository.professional_number_exists.return_value = True

        result = service.professional_number_exists(db, "PRO-001")

        repository.professional_number_exists.assert_called_once_with(
            db,
            "PRO-001",
        )
        assert result is True


# ============================================================
# PatientService
# ============================================================

class TestPatientService:

    @pytest.fixture
    def service(self, repository):
        instance = PatientService()
        instance.repository = repository
        return instance

    def test_get_by_medical_record_number(
        self,
        service,
        repository,
        db,
    ):
        expected = MagicMock()
        repository.get_by_medical_record_number.return_value = expected

        result = service.get_by_medical_record_number(
            db,
            "PAT-001",
        )

        repository.get_by_medical_record_number.assert_called_once_with(
            db,
            "PAT-001",
        )
        assert result is expected


# ============================================================
# AppointmentService
# ============================================================

class TestAppointmentService:

    @pytest.fixture
    def service(self, repository):
        instance = AppointmentService()
        instance.repository = repository
        return instance

    def test_create_appointment(self, service, repository, db):
        data = {"patient_id": "patient-001"}
        expected = MagicMock()
        repository.create.return_value = expected

        result = service.create_appointment(db, obj_in=data)

        repository.create.assert_called_once_with(
            db,
            obj_in=data,
        )
        assert result is expected

    def test_get_appointment(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_id.return_value = expected

        result = service.get_appointment(db, "appointment-001")

        repository.get_by_id.assert_called_once_with(
            db,
            "appointment-001",
        )
        assert result is expected


# ============================================================
# ConsultationService
# ============================================================

class TestConsultationService:

    @pytest.fixture
    def service(self, repository):
        instance = ConsultationService()
        instance.repository = repository
        return instance

    def test_create_consultation(self, service, repository, db):
        data = {"patient_id": "patient-001"}
        expected = MagicMock()
        repository.create.return_value = expected

        result = service.create_consultation(db, obj_in=data)

        repository.create.assert_called_once_with(
            db,
            obj_in=data,
        )
        assert result is expected

    def test_get_consultation(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_id.return_value = expected

        result = service.get_consultation(db, "consultation-001")

        repository.get_by_id.assert_called_once_with(
            db,
            "consultation-001",
        )
        assert result is expected


# ============================================================
# MedicalRecordService
# ============================================================

class TestMedicalRecordService:

    @pytest.fixture
    def service(self, repository):
        instance = MedicalRecordService()
        instance.repository = repository
        return instance

    def test_get_by_patient(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_patient.return_value = expected

        result = service.get_by_patient(db, "patient-001")

        repository.get_by_patient.assert_called_once_with(
            db,
            "patient-001",
        )
        assert result is expected

    def test_get_by_record_number(self, service, repository, db):
        expected = MagicMock()
        repository.get_by_record_number.return_value = expected

        result = service.get_by_record_number(db, "REC-001")

        repository.get_by_record_number.assert_called_once_with(
            db,
            "REC-001",
        )
        assert result is expected
