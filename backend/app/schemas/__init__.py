# Fichier : backend/app/schemas/__init__.py

from app.schemas.common import (
    BaseSchema,
    PaginatedResponse,
    PaginationParams,
    TimestampSchema,
    UUIDSchema,
)

__all__ = [
    "BaseSchema",
    "PaginatedResponse",
    "PaginationParams",
    "TimestampSchema",
    "UUIDSchema",
]
