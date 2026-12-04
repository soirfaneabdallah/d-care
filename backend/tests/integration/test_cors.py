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
