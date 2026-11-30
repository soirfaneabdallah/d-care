# Fichier : backend/app/schemas/medical/vital_sign.py

from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.schemas.common import BaseSchema, UUIDSchema


class VitalSignCreate(BaseSchema):
    medical_record_id: str
    temperature_celsius: Decimal | None = Field(default=None, gt=0, le=100)
    systolic_blood_pressure: int | None = Field(default=None, gt=0, le=400)
    diastolic_blood_pressure: int | None = Field(default=None, gt=0, le=300)
    heart_rate: int | None = Field(default=None, gt=0, le=400)
    respiratory_rate: int | None = Field(default=None, gt=0, le=200)
    oxygen_saturation: Decimal | None = Field(default=None, gt=0, le=100)
    weight_kg: Decimal | None = Field(default=None, gt=0, le=1000)
    height_cm: Decimal | None = Field(default=None, gt=0, le=3000)
    blood_glucose: Decimal | None = Field(default=None, gt=0)
    blood_glucose_unit: str | None = None
    notes: str | None = None
    measured_at: datetime


class VitalSignResponse(UUIDSchema):
    medical_record_id: str
    temperature_celsius: Decimal | None = None
    systolic_blood_pressure: int | None = None
    diastolic_blood_pressure: int | None = None
    heart_rate: int | None = None
    respiratory_rate: int | None = None
    oxygen_saturation: Decimal | None = None
    weight_kg: Decimal | None = None
    height_cm: Decimal | None = None
    blood_glucose: Decimal | None = None
    blood_glucose_unit: str | None = None
    notes: str | None = None
    measured_by_user_id: str
    measured_at: datetime
    created_at: datetime
