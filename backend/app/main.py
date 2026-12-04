from app.core.config import settings as app_settings
from fastapi.middleware.cors import CORSMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
# Fichier : backend/app/main.py

from fastapi import FastAPI

from app.api.v1.api import api_router
from app.middleware.rate_limit import RateLimitMiddleware

app = FastAPI(
    title="D-CARE API",
    description="API de gestion mÃ©dicale D-CARE",
    version="1.0.0",
)

app.add_middleware(RateLimitMiddleware)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    return {
        "application": "D-CARE",
        "message": "Bienvenue sur l'API D-CARE",
        "docs": "/docs",
    }

app.add_middleware(SecurityHeadersMiddleware)

# Configuration CORS : origines explicitement autorisees.
cors_origins = [
    origin.strip().rstrip("/")
    for origin in app_settings.cors_origins.split(",")
    if origin.strip()
]

if app_settings.environment == "production":
    if not cors_origins or "*" in cors_origins:
        raise RuntimeError("Configuration CORS de production invalide.")

    if any(not origin.startswith("https://") for origin in cors_origins):
        raise RuntimeError(
            "Toutes les origines CORS de production doivent utiliser HTTPS."
        )

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Accept",
        "Authorization",
        "Content-Type",
        "Origin",
        "X-Requested-With",
    ],
    expose_headers=[
        "Retry-After",
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
    ],
    max_age=600,
)

