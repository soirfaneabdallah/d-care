# Fichier : backend/app/services/medical_record_service.py

from sqlalchemy.orm import Session

from app.models.medical_record import MedicalRecord
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.services.base_service import BaseService


class MedicalRecordService(BaseService[MedicalRecord]):
    """Gestion mÃ©tier des dossiers mÃ©dicaux."""

    def __init__(self) -> None:
        super().__init__(MedicalRecordRepository())

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
    ) -> MedicalRecord | None:
        return self.repository.get_by_patient(db, patient_id)

    def get_by_record_number(
        self,
        db: Session,
        record_number: str,
    ) -> MedicalRecord | None:
        return self.repository.get_by_record_number(
            db,
            record_number,
        )
