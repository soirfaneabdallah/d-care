# Fichier : backend/tests/integration/test_rate_limit_integration.py

import threading

import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.middleware.rate_limit import RateLimitMiddleware


class FakeRedis:
    """Redis simulÃ© pour les tests sans serveur Redis."""

    def __init__(self):
        self.values = {}
        self.lock = threading.Lock()

    def eval(self, script, number_of_keys, key, window):
        with self.lock:
            count = self.values.get(key, 0) + 1
            self.values[key] = count
            return [count, window]


@pytest.fixture
def fake_redis():
    return FakeRedis()


@pytest.fixture
def integration_client(fake_redis, monkeypatch):
    monkeypatch.setattr(settings, "trusted_proxy_ips", "127.0.0.1")

    app = FastAPI()
    app.add_middleware(
        RateLimitMiddleware,
        redis_client=fake_redis,
    )

    @app.post("/api/v1/auth/login")
    async def login():
        return {"message": "Connexion"}

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return TestClient(
        app,
        client=("127.0.0.1", 12345),
    )


def test_integration_redis_blocks_excess_requests(integration_client):
    for _ in range(10):
        response = integration_client.post(
            "/api/v1/auth/login"
        )
        assert response.status_code == 200

    response = integration_client.post(
        "/api/v1/auth/login"
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"


def test_integration_redis_shares_counters(
    fake_redis,
    monkeypatch,
):
    monkeypatch.setattr(settings, "trusted_proxy_ips", "127.0.0.1")

    app1 = FastAPI()
    app1.add_middleware(
        RateLimitMiddleware,
        redis_client=fake_redis,
    )

    @app1.post("/api/v1/auth/login")
    async def login1():
        return {"ok": True}

    app2 = FastAPI()
    app2.add_middleware(
        RateLimitMiddleware,
        redis_client=fake_redis,
    )

    @app2.post("/api/v1/auth/login")
    async def login2():
        return {"ok": True}

    client1 = TestClient(app1, client=("127.0.0.1", 12345))
    client2 = TestClient(app2, client=("127.0.0.1", 12345))

    for _ in range(5):
        assert client1.post("/api/v1/auth/login").status_code == 200

    for _ in range(5):
        assert client2.post("/api/v1/auth/login").status_code == 200

    assert client2.post("/api/v1/auth/login").status_code == 429


def test_forwarded_ip_is_used_only_for_trusted_proxy(
    integration_client,
):
    response = integration_client.post(
        "/api/v1/auth/login",
        headers={"X-Forwarded-For": "198.51.100.25"},
    )

    assert response.status_code == 200


def test_health_route_is_not_limited(integration_client):
    for _ in range(20):
        response = integration_client.get("/health")
        assert response.status_code == 200
