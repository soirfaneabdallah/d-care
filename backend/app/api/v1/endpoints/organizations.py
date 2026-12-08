
# Fichier : backend/app/api/v1/endpoints/organizations.py

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token

from app.models import (
    Organization,
    OrganizationMembership,
    Professional,
    User,
    UserStatus,
    OrganizationStatus,
    MembershipStatus,
)

from app.schemas.organizations.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationStatusUpdate,
    OrganizationResponse,
)

from app.schemas.organizations.membership import (
    MembershipCreate,
    MembershipUpdate,
    MembershipStatusUpdate,
    MembershipResponse,
)


router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"],
)

security = HTTPBearer(auto_error=False)


# ============================================================
# AUTHENTIFICATION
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
        payload = decode_token(credentials.credentials)

        if payload.get("type") != "access":
            raise ValueError("Invalid token type")

        user_id = payload.get("sub")

        if not user_id:
            raise ValueError("Missing subject")

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré.",
        )

    user = db.get(User, user_id)

    if (
        user is None
        or user.status != UserStatus.ACTIVE
        or not user.is_email_verified
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte inactif ou non vérifié.",
        )

    return user


def get_authenticated_professional(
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
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Profil professionnel introuvable.",
        )

    if str(professional.verification_status).lower().split(".")[-1] != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Votre profil professionnel n'est pas actif.",
        )

    return professional


def get_organization_or_404(
    db: Session,
    organization_id: str,
) -> Organization:

    organization = db.get(Organization, organization_id)

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organisation introuvable.",
        )

    return organization


def get_membership_or_404(
    db: Session,
    membership_id: str,
) -> OrganizationMembership:

    membership = db.get(OrganizationMembership, membership_id)

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Adhésion introuvable.",
        )

    return membership


# ============================================================
# ORGANISATIONS
# ============================================================

@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_organization(
    data: OrganizationCreate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    organization = Organization(
        **data.model_dump()
    )

    try:
        db.add(organization)
        db.commit()
        db.refresh(organization)

        return organization

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Une organisation avec ces informations existe déjà.",
        )


@router.get(
    "",
    response_model=list[OrganizationResponse],
)
def list_organizations(
    skip: int = 0,
    limit: int = 50,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Paramètres de pagination invalides.",
        )

    statement = (
        select(Organization)
        .order_by(Organization.name)
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
def get_organization(
    organization_id: str,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    return get_organization_or_404(db, organization_id)


@router.put(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
def update_organization(
    organization_id: str,
    data: OrganizationUpdate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    organization = get_organization_or_404(
        db,
        organization_id,
    )

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(organization, field, value)

    try:
        db.commit()
        db.refresh(organization)

        return organization

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de modifier cette organisation.",
        )


@router.patch(
    "/{organization_id}/status",
    response_model=OrganizationResponse,
)
def update_organization_status(
    organization_id: str,
    data: OrganizationStatusUpdate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    organization = get_organization_or_404(
        db,
        organization_id,
    )

    organization.status = data.status

    if hasattr(organization, "is_active"):
        organization.is_active = (
            data.status == OrganizationStatus.ACTIVE
        )

    db.commit()
    db.refresh(organization)

    return organization


# ============================================================
# ADHÉSIONS DES PROFESSIONNELS
# ============================================================

@router.post(
    "/memberships",
    response_model=MembershipResponse,
    status_code=status.HTTP_201_CREATED,
)
def request_membership(
    data: MembershipCreate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    professional = get_authenticated_professional(user, db)

    if professional.id != data.professional_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez demander une adhésion que pour votre propre profil.",
        )

    organization = get_organization_or_404(
        db,
        data.organization_id,
    )

    if (
        organization.status != OrganizationStatus.ACTIVE
        or not organization.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cette organisation n'accepte pas de nouvelles adhésions.",
        )

    existing_membership = db.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.professional_id == professional.id,
            OrganizationMembership.organization_id == organization.id,
        )
    )

    if existing_membership is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Une adhésion existe déjà pour ce professionnel et cette organisation.",
        )

    membership = OrganizationMembership(
        professional_id=professional.id,
        organization_id=organization.id,
        role=data.role,
        status=MembershipStatus.PENDING,
        starts_at=data.starts_at,
    )

    try:
        db.add(membership)
        db.commit()
        db.refresh(membership)

        return membership

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Impossible de créer cette demande d'adhésion.",
        )


@router.get(
    "/memberships/me",
    response_model=list[MembershipResponse],
)
def list_my_memberships(
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    professional = get_authenticated_professional(user, db)

    statement = (
        select(OrganizationMembership)
        .where(
            OrganizationMembership.professional_id == professional.id
        )
        .order_by(OrganizationMembership.created_at.desc())
    )

    return list(db.scalars(statement).all())


@router.get(
    "/{organization_id}/memberships",
    response_model=list[MembershipResponse],
)
def list_organization_memberships(
    organization_id: str,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    get_organization_or_404(db, organization_id)

    professional = get_authenticated_professional(user, db)

    statement = (
        select(OrganizationMembership)
        .where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.professional_id == professional.id,
        )
    )

    return list(db.scalars(statement).all())


@router.patch(
    "/memberships/{membership_id}",
    response_model=MembershipResponse,
)
def update_membership(
    membership_id: str,
    data: MembershipUpdate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    professional = get_authenticated_professional(user, db)

    membership = get_membership_or_404(
        db,
        membership_id,
    )

    if membership.professional_id != professional.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez modifier que votre propre adhésion.",
        )

    if membership.status not in (
        MembershipStatus.PENDING,
        MembershipStatus.ACTIVE,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette adhésion ne peut plus être terminée.",
        )

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(membership, field, value)

    db.commit()
    db.refresh(membership)

    return membership


@router.patch(
    "/memberships/{membership_id}/status",
    response_model=MembershipResponse,
)
def update_membership_status(
    membership_id: str,
    data: MembershipStatusUpdate,
    user: User = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):

    professional = get_authenticated_professional(user, db)

    membership = get_membership_or_404(
        db,
        membership_id,
    )

    if membership.professional_id != professional.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez pas modifier le statut de cette adhésion.",
        )

    if data.status != MembershipStatus.ENDED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Seul un administrateur autorisé peut approuver ou modifier le statut d'une adhésion.",
        )

    if membership.status not in (
        MembershipStatus.PENDING,
        MembershipStatus.ACTIVE,
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette adhésion ne peut plus être terminée.",
        )

    membership.status = MembershipStatus.ENDED
    membership.ends_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(membership)

    return membership