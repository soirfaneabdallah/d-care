# Fichier : backend/app/repositories/__init__.py

from app.repositories.appointment_repository import AppointmentRepository
from app.repositories.base import BaseRepository
from app.repositories.consultation_repository import ConsultationRepository
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.patient_repository import PatientRepository
from app.repositories.professional_repository import ProfessionalRepository
from app.repositories.user_repository import UserRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "PatientRepository",
    "ProfessionalRepository",
    "OrganizationRepository",
    "AppointmentRepository",
    "ConsultationRepository",
    "MedicalRecordRepository",
]
