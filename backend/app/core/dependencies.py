# Fichier : backend/app/core/dependencies.py

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Fournit une session SQLAlchemy Ã  une requÃªte API."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
