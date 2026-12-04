# Fichier : backend/tests/integration/test_security_headers.py

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.middleware.security_headers import SecurityHeadersMiddleware


def create_client(monkeypatch, environment):
    monkeypatch.setattr(settings, "environment", environment)

    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return TestClient(app)


def test_security_headers_are_present(monkeypatch):
    client = create_client(monkeypatch, "development")

    try:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert response.headers["Referrer-Policy"] == (
            "strict-origin-when-cross-origin"
        )
        assert response.headers["Permissions-Policy"] == "payment=(), usb=()"
    finally:
        client.close()


def test_hsts_is_enabled_in_production(monkeypatch):
    client = create_client(monkeypatch, "production")

    try:
        response = client.get("/health")

        assert response.headers["Strict-Transport-Security"] == (
            "max-age=31536000; includeSubDomains"
        )
    finally:
        client.close()


def test_hsts_is_not_enabled_in_development(monkeypatch):
    client = create_client(monkeypatch, "development")

    try:
        response = client.get("/health")

        assert "Strict-Transport-Security" not in response.headers
    finally:
        client.close()


def test_existing_security_headers_are_not_overwritten(monkeypatch):
    monkeypatch.setattr(settings, "environment", "development")

    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/custom")
    def custom():
        from fastapi.responses import Response

        return Response(
            content="ok",
            headers={"X-Frame-Options": "SAMEORIGIN"},
        )

    client = TestClient(app)

    try:
        response = client.get("/custom")
        assert response.headers["X-Frame-Options"] == "SAMEORIGIN"
    finally:
        client.close()
