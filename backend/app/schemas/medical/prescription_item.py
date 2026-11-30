# Fichier : backend/app/schemas/medical/prescription_item.py

from pydantic import Field

from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class PrescriptionItemCreate(BaseSchema):
    prescription_id: str
    medication_name: str = Field(min_length=1, max_length=200)
    active_ingredient: str | None = Field(default=None, max_length=200)
    pharmaceutical_form: str | None = Field(default=None, max_length=100)
    dosage: str = Field(min_length=1, max_length=200)
    route: str = Field(min_length=1, max_length=100)
    frequency: str = Field(min_length=1, max_length=200)
    duration_days: int | None = Field(default=None, gt=0, le=3650)
    quantity: str | None = Field(default=None, max_length=100)
    instructions: str | None = None


class PrescriptionItemUpdate(BaseSchema):
    medication_name: str | None = Field(default=None, min_length=1, max_length=200)
    active_ingredient: str | None = Field(default=None, max_length=200)
    pharmaceutical_form: str | None = Field(default=None, max_length=100)
    dosage: str | None = Field(default=None, min_length=1, max_length=200)
    route: str | None = Field(default=None, min_length=1, max_length=100)
    frequency: str | None = Field(default=None, min_length=1, max_length=200)
    duration_days: int | None = Field(default=None, gt=0, le=3650)
    quantity: str | None = Field(default=None, max_length=100)
    instructions: str | None = None


class PrescriptionItemResponse(UUIDSchema, TimestampSchema):
    prescription_id: str
    medication_name: str
    active_ingredient: str | None = None
    pharmaceutical_form: str | None = None
    dosage: str
    route: str
    frequency: str
    duration_days: int | None = None
    quantity: str | None = None
    instructions: str | None = None
