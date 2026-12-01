# Fichier : backend/app/api/v1/endpoints/health.py

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """VÃ©rifie que l'API rÃ©pond."""
    return {
        "status": "ok",
        "application": "D-CARE",
    }
