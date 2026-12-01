# Fichier : backend/app/services/patient_service.py

from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.repositories.patient_repository import PatientRepository
from app.services.base_service import BaseService


class PatientService(BaseService[Patient]):
    """Gestion mÃ©tier des patients."""

    def __init__(self) -> None:
        super().__init__(PatientRepository())

    def get_by_medical_record_number(
        self,
        db: Session,
        medical_record_number: str,
    ) -> Patient | None:
        return self.repository.get_by_medical_record_number(
            db,
            medical_record_number,
        )
