# Fichier : backend/app/middleware/__init__.py

from app.middleware.rate_limit import RateLimitMiddleware

__all__ = ["RateLimitMiddleware"]
