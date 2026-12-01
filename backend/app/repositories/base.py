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
