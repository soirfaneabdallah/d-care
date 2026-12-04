# Fichier : backend/app/middleware/rate_limit.py

import asyncio
import ipaddress
import threading
import time

from collections import defaultdict, deque

import redis

from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):

    LIMITS = {
        "/auth/login": (10, 60),
        "/auth/register": (5, 3600),
        "/auth/refresh": (30, 60),
        "/auth/resend-verification": (3, 3600),
        "/auth/verify-email": (10, 60),
    }

    REDIS_SCRIPT = """
    local current = redis.call('INCR', KEYS[1])

    if current == 1 then
        redis.call('EXPIRE', KEYS[1], ARGV[1])
    end

    local ttl = redis.call('TTL', KEYS[1])

    return {current, ttl}
    """

    def __init__(self, app, redis_client=None):
        super().__init__(app)

        self.requests = defaultdict(deque)
        self.lock = threading.Lock()

        self.redis_client = redis_client or redis.Redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=0.2,
            socket_timeout=0.5,
        )

        self.prefix = settings.rate_limit_redis_prefix

        self.trusted_proxies = self._parse_trusted_proxies(
            settings.trusted_proxy_ips
        )

    @staticmethod
    def _parse_trusted_proxies(value):
        networks = []

        for item in value.split(","):
            item = item.strip()

            if not item:
                continue

            try:
                networks.append(ipaddress.ip_network(item, strict=False))
            except ValueError as exc:
                raise ValueError(
                    f"Adresse de proxy invalide dans trusted_proxy_ips : {item}"
                ) from exc

        return networks

    def _is_trusted_proxy(self, address):
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            return False

        return any(ip in network for network in self.trusted_proxies)

    def _get_client_ip(self, request: Request) -> str:
        if request.client is None:
            return "unknown"

        peer = request.client.host

        # Sans proxy explicitement approuvÃ©, X-Forwarded-For est ignorÃ©.
        if not self._is_trusted_proxy(peer):
            return peer

        forwarded = request.headers.get("x-forwarded-for")

        if not forwarded:
            return peer

        addresses = [item.strip() for item in forwarded.split(",")]

        try:
            for address in addresses:
                ipaddress.ip_address(address)
        except ValueError:
            return peer

        # Parcours de la chaÃ®ne depuis le proxy le plus proche.
        chain = addresses + [peer]

        for address in reversed(chain):
            if not self._is_trusted_proxy(address):
                return address

        return addresses[0] if addresses else peer

    @classmethod
    def _get_policy(cls, path):
        normalized = path.rstrip("/")

        for suffix, policy in cls.LIMITS.items():
            if normalized.endswith(suffix):
                return policy

        return None

    def _local_limit(self, key, limit, window):
        now = time.monotonic()

        with self.lock:
            bucket = self.requests[key]

            while bucket and now - bucket[0] >= window:
                bucket.popleft()

            if len(bucket) >= limit:
                retry_after = max(
                    1,
                    int(window - (now - bucket[0])),
                )
                return True, retry_after, len(bucket)

            bucket.append(now)

            if len(self.requests) > 10000:
                stale_keys = [
                    item
                    for item, timestamps in self.requests.items()
                    if not timestamps
                    or now - timestamps[-1] >= window
                ]

                for item in stale_keys:
                    self.requests.pop(item, None)

            return False, 0, len(bucket)

    async def _redis_limit(self, key, limit, window):
        redis_key = f"{self.prefix}:{key}"

        result = await asyncio.to_thread(
            self.redis_client.eval,
            self.REDIS_SCRIPT,
            1,
            redis_key,
            window,
        )

        count = int(result[0])
        ttl = max(1, int(result[1]))

        return count > limit, ttl, count

    async def dispatch(self, request: Request, call_next):
        if request.method not in {"GET", "POST"}:
            return await call_next(request)

        policy = self._get_policy(request.url.path)

        if policy is None:
            return await call_next(request)

        limit, window = policy
        client_ip = self._get_client_ip(request)

        key = (
            f"{client_ip}:"
            f"{request.method}:"
            f"{request.url.path.rstrip('/')}"
        )

        try:
            limited, retry_after, count = await self._redis_limit(
                key,
                limit,
                window,
            )

        except (RedisError, OSError, TimeoutError, ConnectionError):
            # Le fallback local est rÃ©servÃ© au dÃ©veloppement.
            if settings.environment == "development":
                limited, retry_after, count = self._local_limit(
                    key,
                    limit,
                    window,
                )
            else:
                return JSONResponse(
                    status_code=503,
                    content={
                        "detail": (
                            "Service de protection temporairement indisponible."
                        )
                    },
                )

        if limited:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": (
                        "Trop de requÃªtes. "
                        "Veuillez rÃ©essayer ultÃ©rieurement."
                    )
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                },
            )

        response = await call_next(request)

        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, limit - count)
        )

        return response
