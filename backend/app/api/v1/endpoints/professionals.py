
# Fichier : backend/app/api/v1/endpoints/professionals.py

from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token

from app.models import (
    User,
    UserStatus,
    Professional,
    ProfessionalType,
    ProfessionalStatus,
    Specialty,
    ProfessionalSpecialty,
    SpecialtyVerificationStatus,
)

from app.schemas.professionals.professional import (
    ProfessionalProfileUpdate,
    ProfessionalResponse,
    ProfessionalDirectoryResponse,
    ProfessionalVerificationStatusResponse,
    ProfessionalSpecialtyCreate,
    ProfessionalSpecialtyResponse,
    ProfessionalSpecialtyDetailResponse,
    SpecialtyAssociationCreate,
    SpecialtyResponse,
)

router = APIRouter(
    prefix="/professionals",
    tags=["Professionals"],
)

security = HTTPBearer(auto_error=False)


# ============================================================
# AUTHENTIFICATION ET AUTORISATION
# ============================================================

def get_authenticated_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentification requise.",
        )

    try:
        payload = decode_token(
            credentials.credentials,
            expected_type="access",
        )
        user_id = payload.get("sub")

        if not user_id:
            raise ValueError("Token sans identifiant utilisateur.")

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré.",
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur introuvable.",
        )

    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Votre compte n'est pas actif.",
        )

    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Votre adresse e-mail doit être vérifiée.",
        )

    return user


def get_current_professional(
    user: User,
    db: Session,
) -> Professional:
    professional = db.scalar(
        select(Professional).where(
            Professional.user_id == user.id
        )
    )

    if professional is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun profil professionnel associé à ce compte.",
        )

    return professional


def ensure_professional_can_manage_profile(
    professional: Professional,
) -> None:
    if professional.verification_status in (
        ProfessionalStatus.SUSPENDED,
        ProfessionalStatus.DISABLED,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Votre profil professionnel ne permet pas cette opération.",
        )


def build_directory_response(
    professional: Professional,
    user: User,
) -> dict:
    return {
        "id": professional.id,
        "professional_number": professional.professional_number,
        "profession": professional.profession,
        "other_profession": professional.other_profession,
        "qualification": professional.qualification,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }


# ============================================================
# PROFIL PERSONNEL
# ============================================================

@router.get(
    "/me",
    response_model=ProfessionalResponse,
)
def get_my_professional_profile(
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)
    return professional


@router.patch(
    "/me",
    response_model=ProfessionalResponse,
)
def update_my_professional_profile(
    data: ProfessionalProfileUpdate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)

    ensure_professional_can_manage_profile(professional)

    update_data = data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Aucune modification fournie.",
        )

    new_profession = update_data.get(
        "profession",
        professional.profession,
    )

    new_other_profession = update_data.get(
        "other_profession",
        professional.other_profession,
    )

    if new_profession == ProfessionalType.OTHER:
        if not new_other_profession or not new_other_profession.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Veuillez préciser votre profession.",
            )
    else:
        update_data["other_profession"] = None

    for field, value in update_data.items():
        setattr(professional, field, value)

    # Toute modification nécessite une nouvelle vérification.
    professional.verification_status = (
        ProfessionalStatus.PENDING_VERIFICATION
    )
    professional.verified_at = None
    professional.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(professional)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible d'enregistrer les modifications.",
        )

    return professional


@router.get(
    "/me/verification-status",
    response_model=ProfessionalVerificationStatusResponse,
)
def get_my_verification_status(
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)

    return {
        "professional_id": professional.id,
        "verification_status": professional.verification_status,
        "verified_at": professional.verified_at,
    }


# ============================================================
# ANNUAIRE DES PROFESSIONNELS
# ============================================================

@router.get(
    "/directory",
    response_model=list[ProfessionalDirectoryResponse],
)
def search_professionals(
    q: str | None = Query(default=None, min_length=2, max_length=100),
    profession: ProfessionalType | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(Professional, User)
        .join(User, Professional.user_id == User.id)
        .where(
            Professional.verification_status == ProfessionalStatus.ACTIVE,
            User.status == UserStatus.ACTIVE,
            User.is_email_verified.is_(True),
        )
    )

    if profession is not None:
        statement = statement.where(
            Professional.profession == profession
        )

    if q:
        search = f"%{q.strip()}%"

        statement = statement.where(
            or_(
                User.first_name.ilike(search),
                User.last_name.ilike(search),
                Professional.professional_number.ilike(search),
                Professional.other_profession.ilike(search),
                Professional.qualification.ilike(search),
            )
        )

    statement = (
        statement
        .order_by(User.last_name, User.first_name)
        .offset(skip)
        .limit(limit)
    )

    results = db.execute(statement).all()

    return [
        build_directory_response(professional, account)
        for professional, account in results
    ]


@router.get(
    "/directory/number/{professional_number}",
    response_model=ProfessionalDirectoryResponse,
)
def get_professional_by_number(
    professional_number: str,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    result = db.execute(
        select(Professional, User)
        .join(User, Professional.user_id == User.id)
        .where(
            Professional.professional_number == professional_number,
            Professional.verification_status == ProfessionalStatus.ACTIVE,
            User.status == UserStatus.ACTIVE,
            User.is_email_verified.is_(True),
        )
    ).first()

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Professionnel introuvable.",
        )

    professional, account = result

    return build_directory_response(professional, account)


@router.get(
    "/directory/{professional_id}",
    response_model=ProfessionalDirectoryResponse,
)
def get_professional_from_directory(
    professional_id: str,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    result = db.execute(
        select(Professional, User)
        .join(User, Professional.user_id == User.id)
        .where(
            Professional.id == professional_id,
            Professional.verification_status == ProfessionalStatus.ACTIVE,
            User.status == UserStatus.ACTIVE,
            User.is_email_verified.is_(True),
        )
    ).first()

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Professionnel introuvable.",
        )

    professional, account = result

    return build_directory_response(professional, account)


# ============================================================
# CATALOGUE DES SPÉCIALITÉS
# ============================================================

@router.get(
    "/specialties",
    response_model=list[SpecialtyResponse],
)
def list_specialties(
    q: str | None = Query(default=None, min_length=2, max_length=100),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    statement = select(Specialty)

    if q:
        search = f"%{q.strip()}%"
        statement = statement.where(
            or_(
                Specialty.name.ilike(search),
                Specialty.code.ilike(search),
            )
        )

    statement = (
        statement
        .order_by(Specialty.name)
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


# ============================================================
# SPÉCIALITÉS DU PROFESSIONNEL
# ============================================================

@router.get(
    "/me/specialties",
    response_model=list[ProfessionalSpecialtyDetailResponse],
)
def get_my_specialties(
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)

    statement = (
        select(ProfessionalSpecialty, Specialty)
        .join(
            Specialty,
            ProfessionalSpecialty.specialty_id == Specialty.id,
        )
        .where(
            ProfessionalSpecialty.professional_id == professional.id
        )
        .order_by(Specialty.name)
    )

    results = db.execute(statement).all()

    return [
        {
            "id": association.id,
            "professional_id": association.professional_id,
            "specialty_id": specialty.id,
            "code": specialty.code,
            "name": specialty.name,
            "description": specialty.description,
            "verification_status": association.verification_status,
            "verified_at": association.verified_at,
            "created_at": association.created_at,
        }
        for association, specialty in results
    ]


@router.post(
    "/me/specialties",
    response_model=ProfessionalSpecialtyResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_specialty_to_my_profile(
    data: SpecialtyAssociationCreate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)

    ensure_professional_can_manage_profile(professional)

    specialty = db.get(Specialty, data.specialty_id)

    if specialty is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Spécialité introuvable.",
        )

    existing = db.scalar(
        select(ProfessionalSpecialty).where(
            ProfessionalSpecialty.professional_id == professional.id,
            ProfessionalSpecialty.specialty_id == specialty.id,
        )
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette spécialité est déjà associée à votre profil.",
        )

    association = ProfessionalSpecialty(
        professional_id=professional.id,
        specialty_id=specialty.id,
        verification_status=SpecialtyVerificationStatus.PENDING,
    )

    db.add(association)

    try:
        db.commit()
        db.refresh(association)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette spécialité est déjà associée à votre profil.",
        )

    return association


@router.delete(
    "/me/specialties/{association_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_specialty_from_my_profile(
    association_id: str,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    professional = get_current_professional(user, db)

    ensure_professional_can_manage_profile(professional)

    association = db.scalar(
        select(ProfessionalSpecialty).where(
            ProfessionalSpecialty.id == association_id,
            ProfessionalSpecialty.professional_id == professional.id,
        )
    )

    if association is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Association de spécialité introuvable.",
        )

    db.delete(association)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
