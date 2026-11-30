
# Fichier : backend/tests/unit/test_schemas.py

import pytest

from pydantic import ValidationError

# Schémas communs
from app.schemas.common import (
    BaseSchema,
    PaginationParams,
    PaginatedResponse,
)

# Identité
from app.schemas.identity.user import (
    UserCreate,
    UserUpdate,
    UserLogin,
    PasswordChange,
    AccountActivation,
)

# Organisations
from app.schemas.organizations.organization import (
    OrganizationCreate,
    OrganizationUpdate,
)

from app.schemas.organizations.membership import (
    MembershipCreate,
    MembershipUpdate,
)

# Professionnels
from app.schemas.professionals.professional import (
    ProfessionalCreate,
    ProfessionalUpdate,
    SpecialtyCreate,
    ProfessionalSpecialtyCreate,
)

# Patients
from app.schemas.patients.patient import (
    PatientCreate,
    PatientUpdate,
)

from app.schemas.patients.patient_account import (
    PatientAccountCreate,
)

# Médical
from app.schemas.medical.care_relationship import CareRelationshipCreate
from app.schemas.medical.appointment import AppointmentCreate
from app.schemas.medical.consultation import ConsultationCreate
from app.schemas.medical.medical_record import MedicalRecordCreate
from app.schemas.medical.medical_history import MedicalHistoryCreate
from app.schemas.medical.medical_allergy import MedicalAllergyCreate
from app.schemas.medical.medical_condition import MedicalConditionCreate
from app.schemas.medical.vital_sign import VitalSignCreate
from app.schemas.medical.medical_document import MedicalDocumentMetadataCreate
from app.schemas.medical.medical_prescription import MedicalPrescriptionCreate
from app.schemas.medical.prescription_item import PrescriptionItemCreate
from app.schemas.medical.consultation_note import ConsultationNoteCreate
from app.schemas.medical.consultation_diagnosis import ConsultationDiagnosisCreate
from app.schemas.medical.treatment import TreatmentCreate
from app.schemas.medical.care_plan import CarePlanCreate
from app.schemas.medical.care_plan_item import CarePlanItemCreate
from app.schemas.medical.medical_referral import MedicalReferralCreate
from app.schemas.medical.medical_event import MedicalEventCreate


# ============================================================
# COMMON
# ============================================================

def test_pagination_default_values():
    pagination = PaginationParams()

    assert pagination.page == 1
    assert pagination.page_size == 20


def test_pagination_rejects_invalid_page():
    with pytest.raises(ValidationError):
        PaginationParams(page=0)


def test_pagination_rejects_excessive_page_size():
    with pytest.raises(ValidationError):
        PaginationParams(page_size=101)


def test_base_schema_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        BaseSchema(unexpected_field="value")


def test_paginated_response():
    response = PaginatedResponse(
        items=[{"id": "123"}],
        total=1,
        page=1,
        page_size=20,
        total_pages=1,
    )

    assert response.total == 1
    assert response.page == 1
    assert len(response.items) == 1


# ============================================================
# USER
# ============================================================

def test_user_create_valid():
    user = UserCreate(
        email="test@example.com",
        first_name="Ali",
        last_name="Mohamed",
    )

    assert user.email == "test@example.com"
    assert user.first_name == "Ali"


def test_user_create_normalizes_email():
    user = UserCreate(
        email=" TEST@EXAMPLE.COM ",
        first_name="Ali",
        last_name="Mohamed",
    )

    assert user.email == "test@example.com"


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="invalid-email",
            first_name="Ali",
            last_name="Mohamed",
        )


def test_user_update():
    user = UserUpdate(first_name="Ahmed")

    assert user.first_name == "Ahmed"
    assert user.last_name is None


def test_user_login():
    login = UserLogin(
        email="test@example.com",
        password="Password123!",
    )

    assert login.email == "test@example.com"


def test_password_change_accepts_strong_password():
    password = PasswordChange(
        current_password="OldPassword123!",
        new_password="NewPassword123!",
    )

    assert password.new_password == "NewPassword123!"


@pytest.mark.parametrize(
    "password",
    [
        "short",
        "alllowercase123!",
        "ALLUPPERCASE123!",
        "NoDigitsPassword!",
        "NoSpecialCharacter123",
    ],
)
def test_password_change_rejects_weak_password(password):
    with pytest.raises(ValidationError):
        PasswordChange(
            current_password="OldPassword123!",
            new_password=password,
        )


def test_account_activation():
    activation = AccountActivation(
        invitation_token="a" * 30,
        new_password="NewPassword123!",
    )

    assert activation.invitation_token == "a" * 30


# ============================================================
# ORGANIZATIONS
# ============================================================

def test_organization_create_requires_name():
    with pytest.raises(ValidationError):
        OrganizationCreate()


def test_organization_update_allows_partial_update():
    organization = OrganizationUpdate(name="Nouvelle clinique")

    assert organization.name == "Nouvelle clinique"


def test_membership_create_requires_identifiers():
    with pytest.raises(ValidationError):
        MembershipCreate()


def test_membership_update_allows_partial_update():
    membership = MembershipUpdate()

    assert membership.role is None


# ============================================================
# PROFESSIONALS
# ============================================================

def test_professional_create_requires_user():
    with pytest.raises(ValidationError):
        ProfessionalCreate()


def test_professional_update_allows_partial_update():
    professional = ProfessionalUpdate(
        professional_number="PRO-2026-001"
    )

    assert professional.professional_number == "PRO-2026-001"


def test_specialty_create():
    specialty = SpecialtyCreate(
        code="CARDIO",
        name="Cardiologie",
    )

    assert specialty.code == "CARDIO"


def test_professional_specialty_requires_ids():
    with pytest.raises(ValidationError):
        ProfessionalSpecialtyCreate()


# ============================================================
# PATIENTS
# ============================================================

def test_patient_create_valid():
    patient = PatientCreate(
        medical_record_number="PAT-001",
        first_name="Fatima",
        last_name="Ali",
    )

    assert patient.medical_record_number == "PAT-001"


def test_patient_create_requires_identity():
    with pytest.raises(ValidationError):
        PatientCreate(
            medical_record_number="PAT-001",
        )


def test_patient_update_allows_partial_update():
    patient = PatientUpdate(first_name="Amina")

    assert patient.first_name == "Amina"


def test_patient_account_create():
    from app.models import PatientAccountRelationship

    account = PatientAccountCreate(
        patient_id="patient-001",
        user_id="user-001",
        relationship_type=PatientAccountRelationship.SELF,
    )

    assert account.patient_id == "patient-001"


# ============================================================
# CARE RELATIONSHIP
# ============================================================

def test_care_relationship_requires_patient_and_professional():
    with pytest.raises(ValidationError):
        CareRelationshipCreate()


# ============================================================
# APPOINTMENT
# ============================================================

def test_appointment_rejects_invalid_schedule():
    from app.models import AppointmentType

    with pytest.raises(ValidationError):
        AppointmentCreate(
            patient_id="patient-001",
            professional_id="professional-001",
            appointment_type=AppointmentType.IN_PERSON,
            scheduled_start="2026-12-01T12:00:00",
            scheduled_end="2026-12-01T10:00:00",
        )


def test_appointment_accepts_valid_schedule():
    from app.models import AppointmentType

    appointment = AppointmentCreate(
        patient_id="patient-001",
        professional_id="professional-001",
        appointment_type=AppointmentType.IN_PERSON,
        scheduled_start="2026-12-01T10:00:00",
        scheduled_end="2026-12-01T11:00:00",
    )

    assert appointment.scheduled_end > appointment.scheduled_start


# ============================================================
# CONSULTATION AND MEDICAL RECORD
# ============================================================

def test_consultation_requires_patient_and_professional():
    with pytest.raises(ValidationError):
        ConsultationCreate()


def test_medical_record_requires_patient():
    with pytest.raises(ValidationError):
        MedicalRecordCreate()


# ============================================================
# MEDICAL HISTORY
# ============================================================

def test_medical_history_requires_title():
    with pytest.raises(ValidationError):
        MedicalHistoryCreate(
            medical_record_id="record-001",
            history_type="MEDICAL",
        )


# ============================================================
# MEDICAL ALLERGY
# ============================================================

def test_medical_allergy_requires_substance():
    with pytest.raises(ValidationError):
        MedicalAllergyCreate(
            medical_record_id="record-001",
            severity="MILD",
        )


# ============================================================
# MEDICAL CONDITION
# ============================================================

def test_medical_condition_requires_name():
    with pytest.raises(ValidationError):
        MedicalConditionCreate(
            medical_record_id="record-001",
            severity="MILD",
            diagnosed_at="2026-01-01",
        )


# ============================================================
# VITAL SIGNS
# ============================================================

def test_vital_sign_rejects_invalid_temperature():
    with pytest.raises(ValidationError):
        VitalSignCreate(
            medical_record_id="record-001",
            temperature_celsius=-5,
            measured_at="2026-01-01T10:00:00",
        )


def test_vital_sign_rejects_invalid_oxygen_saturation():
    with pytest.raises(ValidationError):
        VitalSignCreate(
            medical_record_id="record-001",
            oxygen_saturation=150,
            measured_at="2026-01-01T10:00:00",
        )


def test_vital_sign_accepts_valid_values():
    vital = VitalSignCreate(
        medical_record_id="record-001",
        temperature_celsius=37,
        heart_rate=75,
        oxygen_saturation=98,
        measured_at="2026-01-01T10:00:00",
    )

    assert vital.heart_rate == 75


# ============================================================
# MEDICAL DOCUMENT
# ============================================================

def test_medical_document_rejects_zero_size():
    from app.models import MedicalDocumentType

    with pytest.raises(ValidationError):
        MedicalDocumentMetadataCreate(
            medical_record_id="record-001",
            document_type=MedicalDocumentType.OTHER,
            title="Document",
            file_name="document.pdf",
            mime_type="application/pdf",
            file_size_bytes=0,
        )


# ============================================================
# PRESCRIPTIONS
# ============================================================

def test_prescription_requires_number():
    with pytest.raises(ValidationError):
        MedicalPrescriptionCreate(
            medical_record_id="record-001",
        )


def test_prescription_item_requires_medication():
    with pytest.raises(ValidationError):
        PrescriptionItemCreate(
            prescription_id="prescription-001",
        )


# ============================================================
# CONSULTATION NOTES
# ============================================================

def test_consultation_note_rejects_empty_content():
    from app.models import ConsultationNoteType

    with pytest.raises(ValidationError):
        ConsultationNoteCreate(
            consultation_id="consultation-001",
            note_type=ConsultationNoteType.OTHER,
            content="",
        )


# ============================================================
# DIAGNOSIS
# ============================================================

def test_consultation_diagnosis_requires_name():
    with pytest.raises(ValidationError):
        ConsultationDiagnosisCreate(
            consultation_id="consultation-001",
            diagnosis_type="PRIMARY",
        )


# ============================================================
# TREATMENT
# ============================================================

def test_treatment_requires_name():
    with pytest.raises(ValidationError):
        TreatmentCreate(
            medical_record_id="record-001",
        )


# ============================================================
# CARE PLAN
# ============================================================

def test_care_plan_requires_title():
    with pytest.raises(ValidationError):
        CarePlanCreate(
            medical_record_id="record-001",
        )


def test_care_plan_item_requires_title():
    with pytest.raises(ValidationError):
        CarePlanItemCreate(
            care_plan_id="plan-001",
            item_type="OTHER",
        )


# ============================================================
# MEDICAL REFERRAL
# ============================================================

def test_medical_referral_requires_reason():
    with pytest.raises(ValidationError):
        MedicalReferralCreate(
            medical_record_id="record-001",
        )


# ============================================================
# MEDICAL EVENT
# ============================================================

def test_medical_event_requires_title():
    with pytest.raises(ValidationError):
        MedicalEventCreate(
            medical_record_id="record-001",
            event_type="OTHER",
            occurred_at="2026-01-01T10:00:00",
        )


# ============================================================
# SECURITY: SENSITIVE FIELDS
# ============================================================

def test_user_response_does_not_expose_password_hash():
    from app.schemas.identity.user import UserResponse

    assert "password_hash" not in UserResponse.model_fields


def test_medical_document_response_does_not_expose_storage_key():
    from app.schemas.medical.medical_document import MedicalDocumentResponse

    assert "storage_key" not in MedicalDocumentResponse.model_fields
