from app.domain.identity.exceptions import (
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
)
from app.domain.identity.use_cases.manage_refresh_token_session import (
    ManageRefreshTokenSession,
)
from app.schemas.identity.user import (
    RefreshTokenRequest,
    LogoutRequest,
)
# Fichier : backend/app/api/v1/endpoints/auth.py
# Description : Routes publiques d'identitÃ© et d'authentification

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.domain.identity.exceptions import (
    AccountAlreadyExistsError,
    AccountNotFoundError,
    AccountNotActiveError,
    EmailNotVerifiedError,
    ExpiredEmailVerificationTokenError,
    InvalidCredentialsError,
    InvalidEmailVerificationTokenError,
)
from app.domain.identity.use_cases.authenticate_user import (
    AuthenticateUser,
)
from app.domain.identity.use_cases.register_user import RegisterUser
from app.domain.identity.use_cases.send_email_verification import (
    SendEmailVerification,
)
from app.domain.identity.use_cases.verify_email import VerifyEmail
from app.schemas.identity.user import (
    EmailResendRequest,
    IdentityMessageResponse,
    TokenResponse,
    UserLogin,
    UserRegister,
)
from app.services.user_service import UserService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@router.post(
    "/register",
    response_model=IdentityMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def register(
    payload: UserRegister,
    db: Session = Depends(get_db),
) -> IdentityMessageResponse:
    """CrÃ©e un compte en attente et dÃ©clenche la vÃ©rification e-mail."""

    try:
        user = RegisterUser().execute(
            db,
            email=payload.email,
            password=payload.password,
            first_name=payload.first_name,
            last_name=payload.last_name,
            phone_number=payload.phone_number,
        )
    except AccountAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    try:
        SendEmailVerification().execute(db, user.id)
    except Exception as exc:
        logger.exception("Ã‰chec de l'envoi du lien de vÃ©rification.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Le compte a Ã©tÃ© crÃ©Ã©, mais l'envoi du lien a Ã©chouÃ©. "
                "Vous pourrez demander un nouvel e-mail."
            ),
        ) from exc

    return IdentityMessageResponse(
        message=(
            "Votre compte a Ã©tÃ© crÃ©Ã©. "
            "Consultez votre boÃ®te e-mail pour vÃ©rifier votre adresse."
        )
    )


@router.get(
    "/verify-email",
    response_model=IdentityMessageResponse,
)
def verify_email(
    token: str = Query(min_length=20, max_length=512),
    db: Session = Depends(get_db),
) -> IdentityMessageResponse:
    """VÃ©rifie une adresse e-mail Ã  partir d'un jeton Ã  usage unique."""

    try:
        VerifyEmail().execute(db, token)

    except ExpiredEmailVerificationTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        ) from exc

    except InvalidEmailVerificationTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except AccountNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return IdentityMessageResponse(
        message="Votre adresse e-mail a Ã©tÃ© vÃ©rifiÃ©e avec succÃ¨s."
    )


@router.post(
    "/resend-verification",
    response_model=IdentityMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def resend_verification(
    payload: EmailResendRequest,
    db: Session = Depends(get_db),
) -> IdentityMessageResponse:
    """Demande un nouveau lien sans rÃ©vÃ©ler l'existence d'un compte."""

    user = UserService().get_by_email(db, payload.email)

    if user is not None and not user.is_email_verified:
        try:
            SendEmailVerification().execute(db, user.id)
        except Exception:
            logger.exception("Ã‰chec du renvoi du lien de vÃ©rification.")

    return IdentityMessageResponse(
        message=(
            "Si un compte non vÃ©rifiÃ© correspond Ã  cette adresse, "
            "un nouveau lien de vÃ©rification sera envoyÃ©."
        )
    )


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    payload: UserLogin,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authentifie un utilisateur et dÃ©livre ses jetons JWT."""

    try:
        tokens = AuthenticateUser().execute(
            db,
            email=payload.email,
            password=payload.password,
        )

    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    except EmailNotVerifiedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except AccountNotActiveError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    return TokenResponse(
        **tokens,
        expires_in=settings.access_token_expire_minutes * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Renouveler une session",
)
def refresh_token(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    """Renouvelle les jetons et rÃ©voque l'ancien Refresh Token."""

    manager = ManageRefreshTokenSession()

    try:
        tokens = manager.refresh_session(
            db,
            payload.refresh_token,
        )
        return TokenResponse(
            **tokens,
            expires_in=settings.access_token_expire_minutes * 60,
        )

    except RefreshTokenReuseError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    except InvalidRefreshTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    except EmailNotVerifiedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc

    except AccountNotActiveError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc


@router.post(
    "/logout",
    response_model=IdentityMessageResponse,
    summary="DÃ©connecter une session",
)
def logout(
    payload: LogoutRequest,
    db: Session = Depends(get_db),
):
    """RÃ©voque le Refresh Token fourni."""

    manager = ManageRefreshTokenSession()

    manager.revoke_session(
        db,
        payload.refresh_token,
    )

    return IdentityMessageResponse(
        message="DÃ©connexion effectuÃ©e."
    )


