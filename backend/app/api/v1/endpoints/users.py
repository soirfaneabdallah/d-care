
# Fichier : backend/app/api/v1/endpoints/users.py
# Description : Gestion sécurisée du compte utilisateur

from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserStatus
from app.schemas.identity.user import PasswordChange
from app.services.refresh_token_service import RefreshTokenService


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

bearer_scheme = HTTPBearer(auto_error=False)


@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
)
def change_password(
    payload: PasswordChange,
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db),
):
    """
    Change le mot de passe de l'utilisateur authentifié.

    Vérifie le mot de passe actuel, applique Argon2id
    et révoque toutes les sessions refresh actives.
    """

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentification requise.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Vérification du JWT : seul un access token est accepté.
    try:
        token_data = decode_token(
            credentials.credentials,
            expected_type="access",
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton invalide ou expiré.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = token_data["sub"]

    # Verrouille le compte pendant la modification.
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .with_for_update()
        .first()
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur introuvable.",
        )

    if (
        user.status != UserStatus.ACTIVE
        or not user.is_email_verified
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Votre compte n'est pas autorisé à effectuer cette opération.",
        )

    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Aucun mot de passe actuel n'est défini pour ce compte.",
        )

    # Vérification du mot de passe actuel.
    if not verify_password(
        payload.current_password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le mot de passe actuel est incorrect.",
        )

    # Empêche de réutiliser le même mot de passe.
    if verify_password(
        payload.new_password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le nouveau mot de passe doit être différent de l'ancien.",
        )

    try:
        # Génération de la nouvelle empreinte Argon2id.
        new_password_hash = hash_password(payload.new_password)

        user.password_hash = new_password_hash
        user.updated_at = datetime.now(timezone.utc)

        # Révocation de toutes les sessions refresh actives.
        refresh_service = RefreshTokenService()

        refresh_service.revoke_all_active_for_user(
            db,
            user_id=user.id,
            now=datetime.now(timezone.utc),
        )

        # Validation atomique du changement et des révocations.
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": (
            "Mot de passe modifié avec succès. "
            "Toutes les sessions de renouvellement ont été révoquées. "
            "Veuillez vous reconnecter."
        )
    }
