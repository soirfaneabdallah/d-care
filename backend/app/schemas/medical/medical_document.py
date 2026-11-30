# Fichier : backend/app/schemas/medical/medical_document.py

from datetime import datetime

from pydantic import Field

from app.models import MedicalDocumentStatus, MedicalDocumentType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class MedicalDocumentMetadataCreate(BaseSchema):
    medical_record_id: str
    document_type: MedicalDocumentType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    file_name: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(min_length=3, max_length=150)
    file_size_bytes: int = Field(gt=0)


class MedicalDocumentUpdate(BaseSchema):
    document_type: MedicalDocumentType | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None


class MedicalDocumentStatusUpdate(BaseSchema):
    status: MedicalDocumentStatus


class MedicalDocumentResponse(UUIDSchema, TimestampSchema):
    medical_record_id: str
    document_type: MedicalDocumentType
    title: str
    description: str | None = None
    file_name: str
    mime_type: str
    file_size_bytes: int
    status: MedicalDocumentStatus
    uploaded_by_user_id: str
    uploaded_at: datetime
    # storage_key est volontairement exclu.
