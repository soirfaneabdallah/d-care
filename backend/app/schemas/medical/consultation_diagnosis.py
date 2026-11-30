# Fichier : backend/app/schemas/medical/consultation_diagnosis.py

from datetime import datetime

from pydantic import Field

from app.models import ConsultationDiagnosisType
from app.schemas.common import BaseSchema, UUIDSchema


class ConsultationDiagnosisCreate(BaseSchema):
    consultation_id: str
    diagnosis_name: str = Field(min_length=1, max_length=200)
    diagnosis_code: str | None = Field(default=None, max_length=100)
    diagnosis_type: ConsultationDiagnosisType
    description: str | None = None


class ConsultationDiagnosisUpdate(BaseSchema):
    diagnosis_name: str | None = Field(default=None, min_length=1, max_length=200)
    diagnosis_code: str | None = Field(default=None, max_length=100)
    diagnosis_type: ConsultationDiagnosisType | None = None
    description: str | None = None


class ConsultationDiagnosisResponse(UUIDSchema):
    consultation_id: str
    diagnosis_name: str
    diagnosis_code: str | None = None
    diagnosis_type: ConsultationDiagnosisType
    description: str | None = None
    diagnosed_by_user_id: str
    diagnosed_at: datetime
    created_at: datetime
