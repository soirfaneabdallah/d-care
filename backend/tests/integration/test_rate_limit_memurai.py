# Fichier : backend/tests/integration/test_rate_limit_memurai.py

from uuid import uuid4

import pytest
import redis
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.middleware.rate_limit import RateLimitMiddleware


@pytest.fixture
def real_redis():
    client = redis.Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=3,
        socket_timeout=3,
    )
    assert client.ping() is True
    yield client
    client.close()


def build_client(monkeypatch, redis_client, trusted_proxies="", environment="development",
                 remote_address=("127.0.0.1", 12345)):
    prefix = f"dcare:test:memurai:{uuid4().hex}"

    monkeypatch.setattr(settings, "rate_limit_redis_prefix", prefix)
    monkeypatch.setattr(settings, "trusted_proxy_ips", trusted_proxies)
    monkeypatch.setattr(settings, "environment", environment)

    app = FastAPI()
    app.add_middleware(
        RateLimitMiddleware,
        redis_client=redis_client,
    )

    @app.post("/api/v1/auth/login")
    def login():
        return {"status": "ok"}

    return TestClient(app, client=remote_address), prefix


def cleanup(redis_client, prefix):
    keys = list(redis_client.scan_iter(match=f"{prefix}:*"))
    if keys:
        redis_client.delete(*keys)


def test_real_memurai_enforces_login_limit(monkeypatch, real_redis):
    client, prefix = build_client(monkeypatch, real_redis)

    try:
        for _ in range(10):
            response = client.post("/api/v1/auth/login")
            assert response.status_code == 200

        response = client.post("/api/v1/auth/login")

        assert response.status_code == 429
        assert "Retry-After" in response.headers
    finally:
        client.close()
        cleanup(real_redis, prefix)


def test_trusted_proxy_forwarded_ip_is_respected(monkeypatch, real_redis):
    client, prefix = build_client(
        monkeypatch,
        real_redis,
        trusted_proxies="127.0.0.1",
    )

    try:
        headers = {"X-Forwarded-For": "198.51.100.25"}

        for _ in range(10):
            assert client.post(
                "/api/v1/auth/login",
                headers=headers,
            ).status_code == 200

        assert client.post(
            "/api/v1/auth/login",
            headers=headers,
        ).status_code == 429

        # Une autre IP transmise par le proxy possÃ¨de son propre compteur.
        other = client.post(
            "/api/v1/auth/login",
            headers={"X-Forwarded-For": "198.51.100.26"},
        )
        assert other.status_code == 200
    finally:
        client.close()
        cleanup(real_redis, prefix)


def test_untrusted_client_cannot_spoof_forwarded_ip(monkeypatch, real_redis):
    client, prefix = build_client(
        monkeypatch,
        real_redis,
        trusted_proxies="127.0.0.1",
        remote_address=("198.51.100.10", 12345),
    )

    try:
        for index in range(10):
            response = client.post(
                "/api/v1/auth/login",
                headers={"X-Forwarded-For": f"203.0.113.{index + 1}"},
            )
            assert response.status_code == 200

        response = client.post(
            "/api/v1/auth/login",
            headers={"X-Forwarded-For": "203.0.113.99"},
        )

        assert response.status_code == 429
    finally:
        client.close()
        cleanup(real_redis, prefix)


class UnavailableRedis:
    def eval(self, *args, **kwargs):
        raise redis.exceptions.ConnectionError("Redis indisponible")


def test_production_fails_closed_when_redis_is_unavailable(monkeypatch):
    client, _ = build_client(
        monkeypatch,
        UnavailableRedis(),
        environment="production",
    )

    try:
        response = client.post("/api/v1/auth/login")
        assert response.status_code == 503
    finally:
        client.close()
