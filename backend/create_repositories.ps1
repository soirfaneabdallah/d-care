
# Fichier : backend/configure_cors.ps1

$ErrorActionPreference = "Stop"

$patcher = @'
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
'@

$tests = @'
# Fichier : backend/tests/integration/test_cors.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient


ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8080",
]


def create_client():
    app = FastAPI()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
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

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return TestClient(app)


def test_allowed_frontend_origin():
    client = create_client()

    try:
        response = client.get(
            "/health",
            headers={"Origin": "http://localhost:3000"},
        )

        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == (
            "http://localhost:3000"
        )
        assert response.headers["access-control-allow-credentials"] == "true"
    finally:
        client.close()


def test_second_allowed_frontend_origin():
    client = create_client()

    try:
        response = client.get(
            "/health",
            headers={"Origin": "http://localhost:8080"},
        )

        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == (
            "http://localhost:8080"
        )
    finally:
        client.close()


def test_untrusted_origin_is_not_allowed():
    client = create_client()

    try:
        response = client.get(
            "/health",
            headers={"Origin": "https://untrusted.example"},
        )

        assert response.status_code == 200
        assert "access-control-allow-origin" not in response.headers
    finally:
        client.close()


def test_preflight_request_from_allowed_origin():
    client = create_client()

    try:
        response = client.options(
            "/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )

        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == (
            "http://localhost:3000"
        )
        assert response.headers["access-control-allow-credentials"] == "true"
        assert "POST" in response.headers["access-control-allow-methods"]
    finally:
        client.close()


def test_preflight_request_from_untrusted_origin():
    client = create_client()

    try:
        response = client.options(
            "/health",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "POST",
            },
        )

        assert response.status_code == 400
        assert "access-control-allow-origin" not in response.headers
    finally:
        client.close()
'@

Set-Content -Path "patch_cors.py" -Value $patcher -Encoding UTF8

New-Item -ItemType Directory -Force -Path "tests\integration" | Out-Null
Set-Content -Path "tests\integration\test_cors.py" -Value $tests -Encoding UTF8

Write-Host "`nIntegration de CORS..."
python .\patch_cors.py

if ($LASTEXITCODE -ne 0) {
    throw "Echec de l'integration CORS."
}

Write-Host "`nCompilation..."
python -m py_compile app\main.py tests\integration\test_cors.py

if ($LASTEXITCODE -ne 0) {
    throw "Erreur de compilation."
}

Write-Host "`nTests CORS..."
python -m pytest tests\integration\test_cors.py -v

if ($LASTEXITCODE -ne 0) {
    throw "Les tests CORS ont echoue."
}

Write-Host "`nAudit CORS de l'application..."
@'
from app.main import app
from app.core.config import settings
from fastapi.middleware.cors import CORSMiddleware

middlewares = [
    middleware
    for middleware in app.user_middleware
    if middleware.cls is CORSMiddleware
]

if not middlewares:
    raise SystemExit("ERREUR : CORSMiddleware absent.")

for middleware in middlewares:
    options = middleware.kwargs
    print("Origines :", options.get("allow_origins"))
    print("Credentials :", options.get("allow_credentials"))
    print("Methodes :", options.get("allow_methods"))

    if settings.environment == "production":
        origins = options.get("allow_origins", [])
        if not origins or "*" in origins:
            raise SystemExit("ERREUR : origines de production invalides.")
        if any(not origin.startswith("https://") for origin in origins):
            raise SystemExit("ERREUR : HTTPS obligatoire en production.")

print("CORS configure et verifie.")
'@ | Set-Content -Path "audit_cors_runtime.py" -Encoding UTF8

python .\audit_cors_runtime.py

if ($LASTEXITCODE -ne 0) {
    throw "L'audit CORS a echoue."
}

Write-Host "`nConfiguration CORS terminee."
