# Fichier : backend/app/schemas/medical/care_plan.py

from datetime import date

from pydantic import Field

from app.models import CarePlanStatus
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class CarePlanCreate(BaseSchema):
    medical_record_id: str
    consultation_id: str | None = None
    title: str = Field(min_length=1, max_length=200)
    objectives: str | None = None
    instructions: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class CarePlanUpdate(BaseSchema):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    objectives: str | None = None
    instructions: str | None = None
    status: CarePlanStatus | None = None
    start_date: date | None = None
    end_date: date | None = None


class CarePlanResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    consultation_id: str | None = None
    title: str
    objectives: str | None = None
    instructions: str | None = None
    status: CarePlanStatus
    start_date: date | None = None
    end_date: date | None = None
    created_by_user_id: str
