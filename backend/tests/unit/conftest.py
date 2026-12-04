# Fichier : backend/tests/unit/conftest.py

import pytest
import redis

from app.core.config import settings


# DCare Redis Rate Limit Test Isolation
@pytest.fixture(autouse=True)
def isolate_rate_limit_redis_keys():
    client = redis.Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=3,
        socket_timeout=3,
    )

    prefix = settings.rate_limit_redis_prefix.rstrip(":") + ":"

    try:
        keys = list(client.scan_iter(match=f"{prefix}*", count=500))

        if keys:
            client.delete(*keys)

        yield
    finally:
        client.close()
