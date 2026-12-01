
# Fichier : backend/create_repositories.ps1

$ErrorActionPreference = "Stop"

$RepositoriesPath = Join-Path $PSScriptRoot "app\repositories"

New-Item -ItemType Directory -Force -Path $RepositoriesPath | Out-Null

Write-Host "`nCreation des repositories D-CARE..." -ForegroundColor Cyan

$Files = [ordered]@{

"base.py" = @'
# Fichier : backend/app/repositories/base.py

from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Repository generique pour les operations CRUD."""

    def __init__(self, model: type[ModelType]) -> None:
        self.model = model

    def get_by_id(self, db: Session, record_id: Any) -> ModelType | None:
        return db.get(self.model, record_id)

    def get_multi(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ModelType]:
        if skip < 0:
            raise ValueError("skip doit etre positif ou nul.")
        if limit < 1:
            raise ValueError("limit doit etre superieur a zero.")

        statement = select(self.model).offset(skip).limit(limit)
        return list(db.scalars(statement).all())

    def count(self, db: Session) -> int:
        statement = select(func.count()).select_from(self.model)
        return db.scalar(statement) or 0

    def create(
        self,
        db: Session,
        *,
        obj_in: BaseModel | dict[str, Any],
    ) -> ModelType:
        if isinstance(obj_in, BaseModel):
            data = obj_in.model_dump(exclude_unset=True)
        else:
            data = dict(obj_in)

        db_obj = self.model(**data)
        db.add(db_obj)
        db.flush()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: BaseModel | dict[str, Any],
    ) -> ModelType:
        if isinstance(obj_in, BaseModel):
            data = obj_in.model_dump(exclude_unset=True)
        else:
            data = dict(obj_in)

        for field, value in data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.add(db_obj)
        db.flush()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, db_obj: ModelType) -> ModelType:
        db.delete(db_obj)
        db.flush()
        return db_obj
'@

"user_repository.py" = @'
# Fichier : backend/app/repositories/user_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):

    def __init__(self) -> None:
        super().__init__(User)

    def get_by_email(self, db: Session, email: str) -> User | None:
        statement = select(User).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement)

    def email_exists(self, db: Session, email: str) -> bool:
        statement = select(User.id).where(
            User.email == email.strip().lower()
        )
        return db.scalar(statement) is not None
'@

"patient_repository.py" = @'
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
'@

"professional_repository.py" = @'
# Fichier : backend/app/repositories/professional_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Professional
from app.repositories.base import BaseRepository


class ProfessionalRepository(BaseRepository[Professional]):

    def __init__(self) -> None:
        super().__init__(Professional)

    def get_by_user_id(
        self,
        db: Session,
        user_id: str,
    ) -> Professional | None:
        statement = select(Professional).where(
            Professional.user_id == user_id
        )
        return db.scalar(statement)

    def get_by_professional_number(
        self,
        db: Session,
        professional_number: str,
    ) -> Professional | None:
        statement = select(Professional).where(
            Professional.professional_number == professional_number
        )
        return db.scalar(statement)

    def professional_number_exists(
        self,
        db: Session,
        professional_number: str,
    ) -> bool:
        statement = select(Professional.id).where(
            Professional.professional_number == professional_number
        )
        return db.scalar(statement) is not None

    def get_by_verification_status(
        self,
        db: Session,
        verification_status,
    ) -> list[Professional]:
        statement = select(Professional).where(
            Professional.verification_status == verification_status
        )
        return list(db.scalars(statement).all())
'@

"organization_repository.py" = @'
# Fichier : backend/app/repositories/organization_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Organization
from app.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):

    def __init__(self) -> None:
        super().__init__(Organization)

    def get_by_name(
        self,
        db: Session,
        name: str,
    ) -> list[Organization]:
        statement = select(Organization).where(
            Organization.name.ilike(f"%{name}%")
        )
        return list(db.scalars(statement).all())

    def get_by_registration_number(
        self,
        db: Session,
        registration_number: str,
    ) -> Organization | None:
        statement = select(Organization).where(
            Organization.registration_number == registration_number
        )
        return db.scalar(statement)

    def registration_number_exists(
        self,
        db: Session,
        registration_number: str,
    ) -> bool:
        statement = select(Organization.id).where(
            Organization.registration_number == registration_number
        )
        return db.scalar(statement) is not None
'@

"appointment_repository.py" = @'
# Fichier : backend/app/repositories/appointment_repository.py

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Appointment
from app.repositories.base import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):

    def __init__(self) -> None:
        super().__init__(Appointment)

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.patient_id == patient_id)
            .order_by(Appointment.scheduled_start.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    def get_by_professional(
        self,
        db: Session,
        professional_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.professional_id == professional_id)
            .order_by(Appointment.scheduled_start.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    def get_between_dates(
        self,
        db: Session,
        start: datetime,
        end: datetime,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(
                Appointment.scheduled_start >= start,
                Appointment.scheduled_start < end,
            )
            .order_by(Appointment.scheduled_start.asc())
        )
        return list(db.scalars(statement).all())

    def get_by_status(
        self,
        db: Session,
        status,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Appointment]:
        statement = (
            select(Appointment)
            .where(Appointment.status == status)
            .order_by(Appointment.scheduled_start.asc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())
'@

"consultation_repository.py" = @'
# Fichier : backend/app/repositories/consultation_repository.py

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Consultation
from app.repositories.base import BaseRepository


class ConsultationRepository(BaseRepository[Consultation]):

    def __init__(self) -> None:
        super().__init__(Consultation)

    def get_by_appointment(
        self,
        db: Session,
        appointment_id: str,
    ) -> Consultation | None:
        statement = select(Consultation).where(
            Consultation.appointment_id == appointment_id
        )
        return db.scalar(statement)

    def get_by_patient(
        self,
        db: Session,
        patient_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Consultation]:
        statement = (
            select(Consultation)
            .where(Consultation.patient_id == patient_id)
            .order_by(Consultation.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())

    def get_by_professional(
        self,
        db: Session,
        professional_id: str,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Consultation]:
        statement = (
            select(Consultation)
            .where(Consultation.professional_id == professional_id)
            .order_by(Consultation.started_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(statement).all())
'@

"medical_record_repository.py" = @'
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
'@

"__init__.py" = @'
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
'@
}

# Ecriture effective des fichiers
foreach ($Entry in $Files.GetEnumerator()) {
    $FilePath = Join-Path $RepositoriesPath $Entry.Key
    Set-Content -LiteralPath $FilePath -Value $Entry.Value -Encoding UTF8
    Write-Host "Cree : $($Entry.Key)" -ForegroundColor Green
}

# Verification des fichiers et de leur contenu
$Errors = @()

foreach ($FileName in $Files.Keys) {
    $FilePath = Join-Path $RepositoriesPath $FileName

    if (-not (Test-Path -LiteralPath $FilePath -PathType Leaf)) {
        $Errors += "$FileName : fichier absent"
        continue
    }

    $Content = Get-Content -LiteralPath $FilePath -Raw

    if ([string]::IsNullOrWhiteSpace($Content)) {
        $Errors += "$FileName : fichier vide"
    }
}

if ($Errors.Count -gt 0) {
    Write-Host "`nERREURS :" -ForegroundColor Red
    $Errors | ForEach-Object { Write-Host $_ -ForegroundColor Red }
    exit 1
}

Write-Host "`nLes 9 fichiers ont ete crees et contiennent du code." -ForegroundColor Green

Get-ChildItem -LiteralPath $RepositoriesPath -File |
    Where-Object { $_.Name -in $Files.Keys } |
    Select-Object Name, Length |
    Format-Table -AutoSize

Write-Host "Creation terminee." -ForegroundColor Green
