# Fichier : backend/verify_redis_runtime.py

import sys
from urllib.parse import urlparse

import redis
from app.core.config import settings


def main():
    print("\n=== VERIFICATION REDIS D-CARE ===")

    print(f"Environnement : {settings.environment}")

    parsed = urlparse(settings.redis_url)
    print(
        f"Serveur Redis : {parsed.hostname or 'non defini'}:"
        f"{parsed.port or 6379}"
    )
    print(f"Base Redis : {parsed.path.lstrip('/') or '0'}")

    if not settings.trusted_proxy_ips:
        print("ATTENTION : aucun proxy de confiance configure.")
    else:
        print("Proxies de confiance : configures.")

    client = redis.Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=3,
        socket_timeout=3,
        decode_responses=True,
    )

    try:
        if not client.ping():
            raise RuntimeError("Redis n'a pas repondu au ping.")

        print("\nConnexion Redis : OK")

        info = client.info("persistence")

        print("\nPersistance :")
        print(f"RDB active : {info.get('rdb_bgsave_in_progress') is not None}")
        print(f"Dernier RDB : {info.get('rdb_last_bgsave_status', 'inconnu')}")
        print(f"AOF actif : {info.get('aof_enabled', 0) == 1}")
        print(f"Derniere ecriture AOF : {info.get('aof_last_write_status', 'inconnu')}")

        if settings.environment == "production":
            if parsed.hostname in ("localhost", "127.0.0.1"):
                print("\nATTENTION : Redis utilise une adresse locale.")
            if not settings.trusted_proxy_ips:
                print("ATTENTION : definir les proxys de confiance en production.")

        print("\nVerification terminee.")

    except (redis.RedisError, OSError, RuntimeError) as exc:
        print(f"\nERREUR : connexion Redis impossible : {exc}")
        sys.exit(1)
    finally:
        client.close()


if __name__ == "__main__":
    main()
