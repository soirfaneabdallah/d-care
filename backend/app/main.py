# Fichier : backend/app/main.py

from fastapi import FastAPI

from app.api.v1.api import api_router

app = FastAPI(
    title="D-CARE API",
    description="API de gestion mÃ©dicale D-CARE",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "application": "D-CARE",
        "message": "Bienvenue sur l'API D-CARE",
        "docs": "/docs",
    }
