# Fichier : backend/app/services/appointment_service.py

from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.repositories.appointment_repository import AppointmentRepository
from app.services.base_service import BaseService


class AppointmentService(BaseService[Appointment]):
    """Gestion mÃ©tier des rendez-vous."""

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
