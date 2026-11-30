# Fichier : backend/app/schemas/medical/care_plan_item.py

from datetime import datetime

from pydantic import Field

from app.models import CarePlanItemStatus, CarePlanItemType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class CarePlanItemCreate(BaseSchema):
    care_plan_id: str
    item_type: CarePlanItemType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    scheduled_at: datetime | None = None
    assigned_to_user_id: str | None = None
    notes: str | None = None


class CarePlanItemUpdate(BaseSchema):
    item_type: CarePlanItemType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: CarePlanItemStatus | None = None
    scheduled_at: datetime | None = None
    assigned_to_user_id: str | None = None
    notes: str | None = None


class CarePlanItemResponse(UUIDSchema, TimestampSchema):
    care_plan_id: str
    item_type: CarePlanItemType
    title: str
    description: str | None = None
    status: CarePlanItemStatus
    scheduled_at: datetime | None = None
    completed_at: datetime | None = None
    assigned_to_user_id: str | None = None
    completed_by_user_id: str | None = None
    notes: str | None = None
