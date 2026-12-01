# Fichier : backend/app/repositories/medical_record_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MedicalRecord
from app.repositories.base import BaseRepository


class MedicalRecordRepository(BaseRepository[MedicalRecord]):

    def __init__(self) -> None:
        super().__init__(MedicalRecord)

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
    ) -> MedicalRecord | None:
        statement = select(MedicalRecord).where(
            MedicalRecord.patient_id == patient_id
        )
        return db.scalar(statement)

    def get_by_record_number(
        self,
        db: Session,
        record_number: str,
    ) -> MedicalRecord | None:
        statement = select(MedicalRecord).where(
            MedicalRecord.record_number == record_number
        )
        return db.scalar(statement)

    def record_number_exists(
        self,
        db: Session,
        record_number: str,
    ) -> bool:
        statement = select(MedicalRecord.id).where(
            MedicalRecord.record_number == record_number
        )
        return db.scalar(statement) is not None
