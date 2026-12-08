
# Fichier : backend/app/api/v1/endpoints/patients.py

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token

from app.models.user import User, UserStatus
from app.models.professional import Professional
from app.models.patient import Patient
from app.models.medical_record import MedicalRecord, MedicalRecordStatus
from app.models.care_relationship import (
    CareRelationship,
    CareRelationshipStatus,
    CareRelationshipType,
)

from app.schemas.patients.patient import PatientCreate, PatientResponse


router = APIRouter(
    prefix="/patients",
    tags=["Patients"],
)

security = HTTPBearer(auto_error=False)


# ============================================================
# OUTILS COMMUNS
# ============================================================

def _set_private_cache(response: Response) -> None:
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )


def _get_authorized_professional(
    db: Session,
    credentials: HTTPAuthorizationCredentials | None,
) -> tuple[User, Professional]:
    """Vérifie l'utilisateur et son habilitation professionnelle."""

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
        select(Professional).where(
            Professional.user_id == user.id
        )
    )

    if professional is None:
        raise HTTPException(
            status_code=403,
            detail="Aucun profil professionnel associé à ce compte.",
        )

    verification = getattr(
        professional,
        "verification_status",
        None,
    )

    verification_value = getattr(
        verification,
        "value",
        verification,
    )

    verification_name = getattr(
        verification,
        "name",
        verification_value,
    )

    if (
        str(verification_value).lower() != "active"
        and str(verification_name).lower() != "active"
    ):
        raise HTTPException(
            status_code=403,
            detail="Le profil professionnel n'est pas habilité.",
        )

    professional_status = getattr(
        professional,
        "status",
        None,
    )

    if professional_status is not None:
        status_value = getattr(
            professional_status,
            "value",
            professional_status,
        )

        status_name = getattr(
            professional_status,
            "name",
            status_value,
        )

        if (
            str(status_value).lower() != "active"
            and str(status_name).lower() != "active"
        ):
            raise HTTPException(
                status_code=403,
                detail="Le profil professionnel n'est pas actif.",
            )

    return user, professional


def _get_patient_with_active_relationship(
    db: Session,
    patient_id: str,
    professional_id: str,
) -> Patient | None:
    """Retourne un patient suivi par le professionnel connecté."""

    statement = (
        select(Patient)
        .join(
            CareRelationship,
            CareRelationship.patient_id == Patient.id,
        )
        .where(
            Patient.id == patient_id,
            Patient.is_active.is_(True),
            CareRelationship.professional_id == professional_id,
            CareRelationship.status == CareRelationshipStatus.ACTIVE,
        )
    )

    return db.scalar(statement)


# ============================================================
# CRÉATION D'UN PATIENT
# ============================================================

@router.post(
    "",
    response_model=PatientResponse,
    status_code=201,
)
def create_patient(
    data: PatientCreate,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Crée un patient, son dossier médical et sa relation de soins."""

    user, professional = _get_authorized_professional(
        db,
        credentials,
    )

    existing_patient = db.scalar(
        select(Patient.id).where(
            Patient.medical_record_number == data.medical_record_number
        )
    )

    if existing_patient is not None:
        raise HTTPException(
            status_code=409,
            detail="Ce numéro de patient est déjà utilisé.",
        )

    now = datetime.now(timezone.utc)

    patient = Patient(**data.model_dump())
    db.add(patient)

    try:
        db.flush()

        record_number = f"DCARE-{uuid.uuid4().hex[:16].upper()}"

        medical_record = MedicalRecord(
            patient_id=patient.id,
            record_number=record_number,
            status=MedicalRecordStatus.ACTIVE,
            opened_by_user_id=user.id,
            opened_at=now,
        )

        care_relationship = CareRelationship(
            patient_id=patient.id,
            professional_id=professional.id,
            relationship_type=CareRelationshipType.CONSULTATION,
            status=CareRelationshipStatus.ACTIVE,
            starts_at=now,
            authorized_by_user_id=user.id,
            authorized_at=now,
        )

        db.add_all([
            medical_record,
            care_relationship,
        ])

        db.commit()
        db.refresh(patient)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Conflit lors de la création du patient ou de son dossier.",
        )

    except Exception:
        db.rollback()
        raise

    _set_private_cache(response)

    return patient


# ============================================================
# LISTE ET RECHERCHE DES PATIENTS
# ============================================================

@router.get(
    "",
    response_model=list[PatientResponse],
)
def list_patients(
    response: Response,
    q: str | None = Query(
        default=None,
        min_length=2,
        max_length=100,
        description="Recherche par nom, prénom ou numéro de dossier.",
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """
    Liste les patients suivis par le professionnel connecté.

    Le paramètre q permet également de rechercher un patient.
    """

    _, professional = _get_authorized_professional(
        db,
        credentials,
    )

    statement = (
        select(Patient)
        .join(
            CareRelationship,
            CareRelationship.patient_id == Patient.id,
        )
        .where(
            Patient.is_active.is_(True),
            CareRelationship.professional_id == professional.id,
            CareRelationship.status == CareRelationshipStatus.ACTIVE,
        )
        .distinct()
        .order_by(
            Patient.last_name,
            Patient.first_name,
        )
    )

    if q:
        search_term = f"%{q.strip()}%"

        statement = statement.where(
            or_(
                Patient.first_name.ilike(search_term),
                Patient.last_name.ilike(search_term),
                Patient.medical_record_number.ilike(search_term),
            )
        )

    patients = db.scalars(
        statement.offset(skip).limit(limit)
    ).all()

    _set_private_cache(response)

    return patients


# ============================================================
# CONSULTATION D'UN PATIENT
# ============================================================

@router.get(
    "/{patient_id}",
    response_model=PatientResponse,
)
def get_patient(
    patient_id: str,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Consulte un patient suivi par le professionnel connecté."""

    _, professional = _get_authorized_professional(
        db,
        credentials,
    )

    patient = _get_patient_with_active_relationship(
        db,
        patient_id,
        professional.id,
    )

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient introuvable ou accès non autorisé.",
        )

    _set_private_cache(response)

    return patient


# ============================================================
# MODIFICATION D'UN PATIENT
# ============================================================

@router.put(
    "/{patient_id}",
    response_model=PatientResponse,
)
def update_patient(
    patient_id: str,
    data: PatientCreate,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """Modifie les informations d'un patient autorisé."""

    _, professional = _get_authorized_professional(
        db,
        credentials,
    )

    patient = _get_patient_with_active_relationship(
        db,
        patient_id,
        professional.id,
    )

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient introuvable ou accès non autorisé.",
        )

    update_data = data.model_dump(exclude_unset=True)

    if (
        "medical_record_number" in update_data
        and update_data["medical_record_number"]
        != patient.medical_record_number
    ):
        duplicate = db.scalar(
            select(Patient.id).where(
                Patient.medical_record_number
                == update_data["medical_record_number"],
                Patient.id != patient.id,
            )
        )

        if duplicate is not None:
            raise HTTPException(
                status_code=409,
                detail="Ce numéro de dossier patient est déjà utilisé.",
            )

    for field, value in update_data.items():
        setattr(patient, field, value)

    try:
        db.commit()
        db.refresh(patient)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Conflit lors de la modification du patient.",
        )

    except Exception:
        db.rollback()
        raise

    _set_private_cache(response)

    return patient


# ============================================================
# FIN DE LA RELATION DE SOINS
# ============================================================

@router.patch(
    "/{patient_id}/care-relationship/end",
)
def end_care_relationship(
    patient_id: str,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    """
    Termine uniquement la relation de soins du professionnel connecté.

    Le patient reste actif et ses autres relations de soins sont conservées.
    """

    _, professional = _get_authorized_professional(
        db,
        credentials,
    )

    statement = (
        select(CareRelationship)
        .join(
            Patient,
            Patient.id == CareRelationship.patient_id,
        )
        .where(
            CareRelationship.patient_id == patient_id,
            CareRelationship.professional_id == professional.id,
            CareRelationship.status == CareRelationshipStatus.ACTIVE,
            Patient.is_active.is_(True),
        )
        .order_by(
            desc(CareRelationship.starts_at)
        )
        .limit(1)
    )

    relationship = db.scalar(statement)

    if relationship is None:
        raise HTTPException(
            status_code=404,
            detail="Aucune relation de soins active trouvée.",
        )

    now = datetime.now(timezone.utc)

    relationship.status = CareRelationshipStatus.ENDED
    relationship.ends_at = now

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la clôture de la relation de soins.",
        )

    _set_private_cache(response)

    return {
        "message": "La relation de soins a été terminée.",
        "patient_id": patient_id,
        "professional_id": professional.id,
        "relationship_status": "ended",
        "ends_at": now.isoformat(),
    }
