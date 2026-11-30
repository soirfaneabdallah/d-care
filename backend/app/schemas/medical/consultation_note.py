# Fichier : backend/app/schemas/medical/consultation_note.py

from datetime import datetime

from pydantic import Field

from app.models import ConsultationNoteStatus, ConsultationNoteType
from app.schemas.common import BaseSchema, TimestampSchema, UUIDSchema


class ConsultationNoteCreate(BaseSchema):
    consultation_id: str
    note_type: ConsultationNoteType
    content: str = Field(min_length=1)


class ConsultationNoteUpdate(BaseSchema):
    note_type: ConsultationNoteType | None = None
    content: str | None = Field(default=None, min_length=1)


class ConsultationNoteResponse(UUIDSchema, TimestampSchema):
    consultation_id: str
    note_type: ConsultationNoteType
    content: str
    status: ConsultationNoteStatus
    created_by_user_id: str
    signed_at: datetime | None = None
