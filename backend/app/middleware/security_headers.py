# Fichier : backend/app/middleware/security_headers.py

from app.core.config import settings


class SecurityHeadersMiddleware:
    """Ajoute des en-tetes HTTP de securite aux reponses."""

    def __init__(self, app):
        self.app = app
        self.production = settings.environment == "production"

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_security_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                existing = {key.lower() for key, _ in headers}

                security_headers = {
                    b"x-content-type-options": b"nosniff",
                    b"x-frame-options": b"DENY",
                    b"referrer-policy": b"strict-origin-when-cross-origin",
                    b"permissions-policy": b"payment=(), usb=()",
                }

                if self.production:
                    security_headers[b"strict-transport-security"] = (
                        b"max-age=31536000; includeSubDomains"
                    )

                for name, value in security_headers.items():
                    if name not in existing:
                        headers.append((name, value))

                message["headers"] = headers

            await send(message)

        await self.app(scope, receive, send_with_security_headers)
