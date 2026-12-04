# Fichier : backend/patch_redis_config.py

from pathlib import Path

path = Path(__file__).resolve().parent / "app" / "core" / "config.py"
source = path.read_text(encoding="utf-8-sig")

if "redis_url:" in source:
    print("Configuration Redis dÃ©jÃ  prÃ©sente.")
else:
    anchor = "    login_lockout_minutes: int = 15"

    if anchor not in source:
        raise RuntimeError(
            "Impossible de trouver login_lockout_minutes dans config.py."
        )

    addition = '''
    redis_url: str = "redis://localhost:6379/0"
    trusted_proxy_ips: str = ""
    rate_limit_redis_prefix: str = "dcare:rate-limit"
'''
    source = source.replace(anchor, anchor + "\n" + addition, 1)
    path.write_text(source, encoding="utf-8")
    print("Configuration Redis ajoutÃ©e.")
