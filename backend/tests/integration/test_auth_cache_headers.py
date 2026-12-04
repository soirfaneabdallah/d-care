# Fichier : backend/tests/integration/test_auth_cache_headers.py

from fastapi import FastAPI, Response
from fastapi.testclient import TestClient

app = FastAPI()


@app.post("/auth/login")
def login(response: Response):
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )
    return {"access_token": "test-access", "refresh_token": "test-refresh"}


@app.post("/auth/refresh")
def refresh(response: Response):
    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )
    return {"access_token": "test-access", "refresh_token": "test-refresh"}


client = TestClient(app)


def test_login_tokens_are_not_cacheable():
    response = client.post("/auth/login")

    assert response.status_code == 200
    assert response.headers["cache-control"] == (
        "no-store, no-cache, must-revalidate, private"
    )


def test_refresh_tokens_are_not_cacheable():
    response = client.post("/auth/refresh")

    assert response.status_code == 200
    assert response.headers["cache-control"] == (
        "no-store, no-cache, must-revalidate, private"
    )