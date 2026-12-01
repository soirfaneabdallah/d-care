# Fichier : backend/app/services/__init__.py

from app.services.appointment_service import AppointmentService
from app.services.consultation_service import ConsultationService
from app.services.medical_record_service import MedicalRecordService
from app.services.organization_service import OrganizationService
from app.services.patient_service import PatientService
from app.services.professional_service import ProfessionalService
from app.services.user_service import UserService

__all__ = [
    "AppointmentService",
    "ConsultationService",
    "MedicalRecordService",
    "OrganizationService",
    "PatientService",
    "ProfessionalService",
    "UserService",
]
