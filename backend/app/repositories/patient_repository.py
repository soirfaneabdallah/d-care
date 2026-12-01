# Fichier : backend/app/repositories/patient_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Patient
from app.repositories.base import BaseRepository


class PatientRepository(BaseRepository[Patient]):

    def __init__(self) -> None:
        super().__init__(Patient)

    def get_by_medical_record_number(
        self,
        db: Session,
        medical_record_number: str,
    ) -> Patient | None:
        statement = select(Patient).where(
            Patient.medical_record_number == medical_record_number
        )
        return db.scalar(statement)

    def get_by_name(
        self,
        db: Session,
        first_name: str,
        last_name: str,
    ) -> list[Patient]:
        statement = select(Patient).where(
            Patient.first_name.ilike(f"%{first_name}%"),
            Patient.last_name.ilike(f"%{last_name}%"),
        )
        return list(db.scalars(statement).all())

    def medical_record_number_exists(
        self,
        db: Session,
        medical_record_number: str,
    ) -> bool:
        statement = select(Patient.id).where(
            Patient.medical_record_number == medical_record_number
        )
        return db.scalar(statement) is not None
