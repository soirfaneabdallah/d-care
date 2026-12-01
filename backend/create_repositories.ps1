
# Fichier : backend/create_services.ps1
# Description : Création complète de la couche Services de D-CARE

$ErrorActionPreference = "Stop"

$ServicesPath = ".\app\services"

New-Item -ItemType Directory -Force -Path $ServicesPath | Out-Null

$Files = @{}

$Files["base_service.py"] = @'
# Fichier : backend/app/services/base_service.py

from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import Base
from app.repositories.base import BaseRepository


ModelType = TypeVar("ModelType", bound=Base)


class BaseService(Generic[ModelType]):
    """Service de base pour les opérations métier communes."""

    def __init__(
        self,
        repository: BaseRepository[ModelType],
    ) -> None:
        self.repository = repository

    def get_by_id(
        self,
        db: Session,
        record_id: Any,
    ) -> ModelType | None:
        return self.repository.get_by_id(db, record_id)

    def get_multi(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
    ) -> list[ModelType]:
        return self.repository.get_multi(
            db,
            skip=skip,
            limit=limit,
        )

    def count(self, db: Session) -> int:
        return self.repository.count(db)

    def create(
        self,
        db: Session,
        obj_in: BaseModel | dict[str, Any],
    ) -> ModelType:
        return self.repository.create(db, obj_in=obj_in)

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: BaseModel | dict[str, Any],
    ) -> ModelType:
        return self.repository.update(
            db,
            db_obj=db_obj,
            obj_in=obj_in,
        )

    def delete(
        self,
        db: Session,
        *,
        db_obj: ModelType,
    ) -> ModelType:
        return self.repository.delete(db, db_obj=db_obj)
'@

$Files["user_service.py"] = @'
# Fichier : backend/app/services/user_service.py

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.base_service import BaseService


class UserService(BaseService[User]):
    """Gestion métier des utilisateurs."""

    def __init__(self) -> None:
        super().__init__(UserRepository())

    def get_by_email(
        self,
        db: Session,
        email: str,
    ) -> User | None:
        return self.repository.get_by_email(db, email)

    def email_exists(
        self,
        db: Session,
        email: str,
    ) -> bool:
        return self.repository.email_exists(db, email)
'@

$Files["organization_service.py"] = @'
# Fichier : backend/app/services/organization_service.py

from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.repositories.organization_repository import OrganizationRepository
from app.services.base_service import BaseService


class OrganizationService(BaseService[Organization]):
    """Gestion métier des établissements de santé."""

    def __init__(self) -> None:
        super().__init__(OrganizationRepository())

    def get_by_name(
        self,
        db: Session,
        name: str,
    ) -> list[Organization]:
        return self.repository.get_by_name(db, name)

    def get_by_registration_number(
        self,
        db: Session,
        registration_number: str,
    ) -> Organization | None:
        return self.repository.get_by_registration_number(
            db,
            registration_number,
        )

    def registration_number_exists(
        self,
        db: Session,
        registration_number: str,
    ) -> bool:
        return self.repository.registration_number_exists(
            db,
            registration_number,
        )
'@

$Files["professional_service.py"] = @'
# Fichier : backend/app/services/professional_service.py

from sqlalchemy.orm import Session

from app.models.professional import Professional
from app.repositories.professional_repository import ProfessionalRepository
from app.services.base_service import BaseService


class ProfessionalService(BaseService[Professional]):
    """Gestion métier des professionnels de santé."""

    def __init__(self) -> None:
        super().__init__(ProfessionalRepository())

    def get_by_user_id(
        self,
        db: Session,
        user_id: str,
    ) -> Professional | None:
        return self.repository.get_by_user_id(db, user_id)

    def get_by_professional_number(
        self,
        db: Session,
        professional_number: str,
    ) -> Professional | None:
        return self.repository.get_by_professional_number(
            db,
            professional_number,
        )

    def professional_number_exists(
        self,
        db: Session,
        professional_number: str,
    ) -> bool:
        return self.repository.professional_number_exists(
            db,
            professional_number,
        )
'@

$Files["patient_service.py"] = @'
# Fichier : backend/app/services/patient_service.py

from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.repositories.patient_repository import PatientRepository
from app.services.base_service import BaseService


class PatientService(BaseService[Patient]):
    """Gestion métier des patients."""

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
'@

$Files["appointment_service.py"] = @'
# Fichier : backend/app/services/appointment_service.py

from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.repositories.appointment_repository import AppointmentRepository
from app.services.base_service import BaseService


class AppointmentService(BaseService[Appointment]):
    """Gestion métier des rendez-vous."""

    def __init__(self) -> None:
        super().__init__(AppointmentRepository())

    def create_appointment(
        self,
        db: Session,
        obj_in: dict,
    ) -> Appointment:
        return self.create(db, obj_in)

    def get_appointment(
        self,
        db: Session,
        appointment_id: str,
    ) -> Appointment | None:
        return self.get_by_id(db, appointment_id)
'@

$Files["consultation_service.py"] = @'
# Fichier : backend/app/services/consultation_service.py

from sqlalchemy.orm import Session

from app.models.consultation import Consultation
from app.repositories.consultation_repository import ConsultationRepository
from app.services.base_service import BaseService


class ConsultationService(BaseService[Consultation]):
    """Gestion métier des consultations."""

    def __init__(self) -> None:
        super().__init__(ConsultationRepository())

    def create_consultation(
        self,
        db: Session,
        obj_in: dict,
    ) -> Consultation:
        return self.create(db, obj_in)

    def get_consultation(
        self,
        db: Session,
        consultation_id: str,
    ) -> Consultation | None:
        return self.get_by_id(db, consultation_id)
'@

$Files["medical_record_service.py"] = @'
# Fichier : backend/app/services/medical_record_service.py

from sqlalchemy.orm import Session

from app.models.medical_record import MedicalRecord
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.services.base_service import BaseService


class MedicalRecordService(BaseService[MedicalRecord]):
    """Gestion métier des dossiers médicaux."""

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
'@

$Files["__init__.py"] = @'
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
'@

foreach ($File in $Files.Keys) {
    $FilePath = Join-Path $ServicesPath $File

    Set-Content `
        -Path $FilePath `
        -Value $Files[$File] `
        -Encoding UTF8

    Write-Host "Créé : $FilePath" -ForegroundColor Green
}

Write-Host ""
Write-Host "Couche Services créée avec succès." -ForegroundColor Cyan
Write-Host "Nombre de fichiers : $($Files.Count)" -ForegroundColor Green
