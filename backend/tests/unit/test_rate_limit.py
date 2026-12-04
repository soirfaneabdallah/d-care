# Fichier : backend/tests/unit/test_rate_limit.py

import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.rate_limit import RateLimitMiddleware


@pytest.fixture
def client():
    app = FastAPI()
    app.add_middleware(RateLimitMiddleware)

    @app.post("/api/v1/auth/login")
    async def login():
        return {"message": "Connexion"}

    @app.post("/api/v1/auth/register")
    async def register():
        return {"message": "Inscription"}

    @app.post("/api/v1/auth/refresh")
    async def refresh():
        return {"message": "Renouvellement"}

    @app.post("/api/v1/auth/resend-verification")
    async def resend():
        return {"message": "Email envoyÃ©"}

    @app.get("/api/v1/auth/verify-email")
    async def verify():
        return {"message": "Email vÃ©rifiÃ©"}

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return TestClient(app)


def test_login_rate_limit(client):
    for _ in range(10):
        response = client.post("/api/v1/auth/login")
        assert response.status_code == 200

    response = client.post("/api/v1/auth/login")

    assert response.status_code == 429
    assert "Retry-After" in response.headers


def test_register_rate_limit(client):
    for _ in range(5):
        response = client.post("/api/v1/auth/register")
        assert response.status_code == 200

    response = client.post("/api/v1/auth/register")

    assert response.status_code == 429


def test_refresh_rate_limit(client):
    for _ in range(30):
        response = client.post("/api/v1/auth/refresh")
        assert response.status_code == 200

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 429


def test_resend_verification_rate_limit(client):
    for _ in range(3):
        response = client.post(
            "/api/v1/auth/resend-verification"
        )
        assert response.status_code == 200

    response = client.post(
        "/api/v1/auth/resend-verification"
    )

    assert response.status_code == 429


def test_verify_email_rate_limit(client):
    for _ in range(10):
        response = client.get(
            "/api/v1/auth/verify-email"
        )
        assert response.status_code == 200

    response = client.get(
        "/api/v1/auth/verify-email"
    )

    assert response.status_code == 429


def test_unprotected_route_is_not_limited(client):
    for _ in range(20):
        response = client.get("/health")
        assert response.status_code == 200


def test_rate_limit_headers_are_present(client):
    response = client.post("/api/v1/auth/login")

    assert response.status_code == 200
    assert response.headers["X-RateLimit-Limit"] == "10"
    assert "X-RateLimit-Remaining" in response.headers
