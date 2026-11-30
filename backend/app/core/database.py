
# ============================================================
# Fichier : backend/app/core/database.py
# Description : Connexion et gestion de la base de données
# ============================================================

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


# Configuration spécifique à SQLite
connect_args = {}

if settings.database_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False


# Création du moteur SQLAlchemy
engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)


# Fabrique de sessions
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# Classe de base des modèles ORM
class Base(DeclarativeBase):
    """Classe de base de tous les modèles SQLAlchemy."""

    pass


def get_db() -> Generator[Session, None, None]:
    """
    Fournit une session de base de données à une requête.

    La session est automatiquement fermée à la fin de la requête.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
