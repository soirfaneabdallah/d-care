# ============================================================
# Fichier : backend/app/api/v1/endpoints/medical_records.py
# Description : Consultation sécurisée des dossiers médicaux
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User, UserStatus
from app.models.professional import Professional, ProfessionalStatus
from app.models.patient import Patient
from app.models.medical_record import MedicalRecord
from app.models.care_relationship import (
    CareRelationship,
    CareRelationshipStatus,
)
from app.schemas.medical.medical_record import MedicalRecordResponse


router = APIRouter(
    prefix="/medical-records",
    tags=["Medical Records"],
)

security = HTTPBearer(auto_error=False)


def _set_private_cache(response: Response) -> None:
    """Empêche la mise en cache des données médicales."""
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"


def _get_authorized_professional(
    db: Session,
    credentials: HTTPAuthorizationCredentials | None,
) -> tuple[User, Professional]:
    """Authentifie le compte et vérifie son habilitation professionnelle."""
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentification requise.",
        )

    try:
        payload = decode_token(
            credentials.credentials,
            expected_type="access",
        )
        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Identifiant utilisateur absent.")
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Jeton invalide ou expiré.",
        )

    user = db.get(User, user_id)
    if (
        user is None
        or user.status != UserStatus.ACTIVE
        or not user.is_email_verified
    ):
        raise HTTPException(
            status_code=403,
            detail="Compte utilisateur inactif ou non vérifié.",
        )

    professional = db.scalar(
        select(Professional).where(Professional.user_id == user.id)
    )
    if professional is None:
        raise HTTPException(
            status_code=403,
            detail="Aucun profil professionnel associé à ce compte.",
        )

    if professional.verification_status != ProfessionalStatus.ACTIVE:
        raise HTTPException(
            status_code=403,
            detail="Le profil professionnel n'est pas habilité.",
        )

    return user, professional


def _accessible_record_statement(professional_id: str):
    """Construit une requête limitée aux relations de soins actives."""
    return (
        select(MedicalRecord)
        .join(Patient, Patient.id == MedicalRecord.patient_id)
        .join(
            CareRelationship,
            CareRelationship.patient_id == Patient.id,
        )
        .where(
            Patient.is_active.is_(True),
            CareRelationship.professional_id == professional_id,
            CareRelationship.status == CareRelationshipStatus.ACTIVE,
        )
    )


def _get_accessible_record(
    db: Session,
    record_id: str,
    professional_id: str,
) -> MedicalRecord | None:
    statement = _accessible_record_statement(professional_id).where(
        MedicalRecord.id == record_id
    )
    return db.scalar(statement)


@router.get(
    "",
    response_model=list[MedicalRecordResponse],
)
def list_medical_records(
    response: Response,
    q: str | None = Query(
        default=None,
        min_length=2,
        max_length=100,
        description="Recherche par numéro de dossier, nom ou prénom du patient.",
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Liste les dossiers médicaux associés aux prises en charge actives."""
    _, professional = _get_authorized_professional(db, credentials)

    statement = (
        _accessible_record_statement(professional.id)
        .distinct()
        .order_by(MedicalRecord.opened_at.desc())
    )

    if q:
        search_term = f"%{q.strip()}%"
        statement = statement.where(
            or_(
                MedicalRecord.record_number.ilike(search_term),
                Patient.first_name.ilike(search_term),
                Patient.last_name.ilike(search_term),
                Patient.medical_record_number.ilike(search_term),
            )
        )

    records = db.scalars(
        statement.offset(skip).limit(limit)
    ).all()

    _set_private_cache(response)
    return records


@router.get(
    "/patient/{patient_id}",
    response_model=MedicalRecordResponse,
)
def get_medical_record_by_patient(
    patient_id: str,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Consulte le dossier médical d'un patient pris en charge."""
    _, professional = _get_authorized_professional(db, credentials)

    statement = (
        _accessible_record_statement(professional.id)
        .where(MedicalRecord.patient_id == patient_id)
    )
    record = db.scalar(statement)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Dossier médical introuvable ou accès non autorisé.",
        )

    _set_private_cache(response)
    return record


@router.get(
    "/number/{record_number}",
    response_model=MedicalRecordResponse,
)
def get_medical_record_by_number(
    record_number: str,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Consulte un dossier à partir de son numéro médical."""
    _, professional = _get_authorized_professional(db, credentials)

    statement = (
        _accessible_record_statement(professional.id)
        .where(MedicalRecord.record_number == record_number)
    )
    record = db.scalar(statement)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Dossier médical introuvable ou accès non autorisé.",
        )

    _set_private_cache(response)
    return record


@router.get(
    "/{record_id}",
    response_model=MedicalRecordResponse,
)
def get_medical_record(
    record_id: str,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Consulte un dossier uniquement si la prise en charge est active."""
    _, professional = _get_authorized_professional(db, credentials)

    record = _get_accessible_record(
        db,
        record_id,
        professional.id,
    )
    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Dossier médical introuvable ou accès non autorisé.",
        )

    _set_private_cache(response)
    return record
