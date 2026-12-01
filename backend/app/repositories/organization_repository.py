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
