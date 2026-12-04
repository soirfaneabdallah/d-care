# Fichier : backend/patch_security_headers.py

from pathlib import Path
import re

path = Path("app/main.py")
source = path.read_text(encoding="utf-8-sig")

import_line = (
    "from app.middleware.security_headers import SecurityHeadersMiddleware"
)

if import_line not in source:
    future_match = re.search(
        r"^from __future__ import .+$",
        source,
        flags=re.MULTILINE,
    )

    if future_match:
        position = future_match.end()
        source = source[:position] + "\n" + import_line + source[position:]
    else:
        source = import_line + "\n" + source

if "app.add_middleware(SecurityHeadersMiddleware)" not in source:
    if not re.search(r"\bapp\s*=\s*FastAPI\s*\(", source):
        raise RuntimeError(
            "Impossible de detecter automatiquement la creation de FastAPI."
        )

    marker = re.search(r"^if __name__\s*==\s*['\"]__main__['\"]\s*:", source, re.MULTILINE)

    registration = "\n\napp.add_middleware(SecurityHeadersMiddleware)\n"

    if marker:
        source = source[:marker.start()] + registration + source[marker.start():]
    else:
        source = source.rstrip() + registration

path.write_text(source, encoding="utf-8")
print("Middleware de securite integre dans app/main.py.")
