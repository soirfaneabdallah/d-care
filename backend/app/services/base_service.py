# Fichier : backend/app/services/base_service.py

from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import Base
from app.repositories.base import BaseRepository


ModelType = TypeVar("ModelType", bound=Base)


class BaseService(Generic[ModelType]):
    """Service de base pour les opÃ©rations mÃ©tier communes."""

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
