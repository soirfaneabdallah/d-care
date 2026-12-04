# Fichier : backend/patch_cors.py

from pathlib import Path
import re

path = Path("app/main.py")
source = path.read_text(encoding="utf-8-sig")

cors_import = "from fastapi.middleware.cors import CORSMiddleware"
settings_import = "from app.core.config import settings as app_settings"

if cors_import not in source:
    source = cors_import + "\n" + source

if settings_import not in source:
    source = settings_import + "\n" + source

registration = """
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
"""

if "app.add_middleware(CORSMiddleware" not in source:
    marker = "app.add_middleware(SecurityHeadersMiddleware)"

    if marker not in source:
        raise RuntimeError(
            "Enregistrement du middleware de securite introuvable dans app/main.py."
        )

    source = source.replace(marker, marker + "\n" + registration, 1)

path.write_text(source, encoding="utf-8")
print("Configuration CORS integree.")
