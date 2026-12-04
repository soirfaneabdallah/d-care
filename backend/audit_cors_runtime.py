from app.main import app
from app.core.config import settings
from fastapi.middleware.cors import CORSMiddleware

middlewares = [
    middleware
    for middleware in app.user_middleware
    if middleware.cls is CORSMiddleware
]

if not middlewares:
    raise SystemExit("ERREUR : CORSMiddleware absent.")

for middleware in middlewares:
    options = middleware.kwargs
    print("Origines :", options.get("allow_origins"))
    print("Credentials :", options.get("allow_credentials"))
    print("Methodes :", options.get("allow_methods"))

    if settings.environment == "production":
        origins = options.get("allow_origins", [])
        if not origins or "*" in origins:
            raise SystemExit("ERREUR : origines de production invalides.")
        if any(not origin.startswith("https://") for origin in origins):
            raise SystemExit("ERREUR : HTTPS obligatoire en production.")

print("CORS configure et verifie.")
