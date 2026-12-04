
# ============================================================
# Fichier : backend/app/models/__init__.py
# Description : Point central d'enregistrement des modÃ¨les
# SQLAlchemy de D-CARE
# ============================================================

from app.models.user import User, UserStatus
from app.models.patient import Patient, PatientStatus

from app.models.organization import (
    Organization,
    OrganizationType,
    OrganizationStatus,
)

from app.models.professional import (
    Professional,
    ProfessionalType,
    ProfessionalStatus,
)

from app.models.specialty import (
    Specialty,
    ProfessionalSpecialty,
    SpecialtyVerificationStatus,
)

from app.models.organization_membership import (
    OrganizationMembership,
    OrganizationRole,
    MembershipStatus,
)

from app.models.patient_account import (
    PatientAccount,
    PatientAccountRelationship,
    PatientAccountStatus,
)

from app.models.care_relationship import (
    CareRelationship,
    CareRelationshipType,
    CareRelationshipStatus,
)

from app.models.appointment import (
    Appointment,
    AppointmentStatus,
    AppointmentType,
)

from app.models.consultation import (
    Consultation,
    ConsultationStatus,
)
from app.models.medical_record import (
    MedicalRecord,
    MedicalRecordStatus,
)

from app.models.medical_history import (
    MedicalHistory,
    MedicalHistoryType,
)


from app.models.medical_allergy import (
    AllergySeverity,
    MedicalAllergy,
    MedicalAllergyStatus,
)

from app.models.medical_condition import (
    MedicalCondition,
    MedicalConditionSeverity,
    MedicalConditionStatus,
)
from app.models.vital_sign import VitalSign

from app.models.medical_document import (
    MedicalDocument,
    MedicalDocumentStatus,
    MedicalDocumentType,
)

from app.models.medical_prescription import (
    MedicalPrescription,
    MedicalPrescriptionStatus,
)

from app.models.prescription_item import PrescriptionItem


from app.models.consultation_note import (
    ConsultationNote,
    ConsultationNoteStatus,
    ConsultationNoteType,
)

from app.models.consultation_diagnosis import (
    ConsultationDiagnosis,
    ConsultationDiagnosisType,
)
from app.models.treatment import Treatment, TreatmentStatus

from app.models.care_plan import CarePlan, CarePlanStatus

from app.models.care_plan_item import (
    CarePlanItem,
    CarePlanItemStatus,
    CarePlanItemType,
)

from app.models.medical_referral import (
    MedicalReferral,
    MedicalReferralStatus,
)

from app.models.medical_event import (
    MedicalEvent,
    MedicalEventType,
)

__all__ = [
    "User",
    "UserStatus",
    "Patient",
    "PatientStatus",
    "Organization",
    "OrganizationType",
    "OrganizationStatus",
    "Professional",
    "ProfessionalType",
    "ProfessionalStatus",
    "Specialty",
    "ProfessionalSpecialty",
    "SpecialtyVerificationStatus",
    "OrganizationMembership",
    "OrganizationRole",
    "MembershipStatus",
    "PatientAccount",
    "PatientAccountRelationship",
    "PatientAccountStatus",
    "CareRelationship",
    "CareRelationshipType",
    "CareRelationshipStatus",
    "Appointment",
    "AppointmentStatus",
    "AppointmentType",
    "Consultation",
    "ConsultationStatus",
    "MedicalRecord",
    "MedicalRecordStatus",
    "MedicalHistory",
    "MedicalHistoryType",
    "AllergySeverity",
    "MedicalAllergy",
    "MedicalAllergyStatus",
    "MedicalCondition",
    "MedicalConditionSeverity",
    "MedicalConditionStatus",
    "VitalSign",
    "MedicalDocument",
    "MedicalDocumentStatus",
    "MedicalDocumentType",
    "MedicalPrescription",
    "MedicalPrescriptionStatus",
    "PrescriptionItem",
    "ConsultationNote",
    "ConsultationNoteStatus",
    "ConsultationNoteType",
    "ConsultationDiagnosis",
    "ConsultationDiagnosisType",
    "Treatment",
    "TreatmentStatus",
    "CarePlan",
    "CarePlanStatus",
    "CarePlanItem",
    "CarePlanItemStatus",
    "CarePlanItemType",
    "MedicalReferral",
    "MedicalReferralStatus",
    "MedicalEvent",
    "MedicalEventType",
]

from app.models.email_verification_token import EmailVerificationToken

__all__.append("EmailVerificationToken")

from app.models.refresh_token import RefreshToken

__all__.append("RefreshToken")
