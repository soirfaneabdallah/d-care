# Fichier : backend/patch_account_lockout.py

from pathlib import Path

root = Path(__file__).resolve().parent

def patch_file(relative_path, transform):
    path = root / relative_path
    content = path.read_text(encoding="utf-8-sig")
    updated = transform(content)
    if updated == content:
        print(f"DÃ©jÃ  Ã  jour : {relative_path}")
        return
    path.write_text(updated, encoding="utf-8")
    print(f"ModifiÃ© : {relative_path}")

def patch_user(content):
    if "failed_login_attempts" in content:
        return content

    if "from sqlalchemy import" not in content:
        raise RuntimeError("Import SQLAlchemy introuvable dans User.")

    lines = content.splitlines()
    import_index = next(
        i for i, line in enumerate(lines)
        if line.startswith("from sqlalchemy import")
    )
    lines.insert(import_index, "from sqlalchemy import DateTime, Integer")

    content = "\n".join(lines) + "\n"

    if "Mapped[" not in content or "mapped_column" not in content:
        raise RuntimeError("Le modÃ¨le User n'utilise pas mapped_column.")

    marker = '__tablename__ = "users"'
    if marker not in content:
        marker = "__tablename__ = 'users'"
    if marker not in content:
        raise RuntimeError("Table users introuvable dans le modÃ¨le User.")

    fields = '''

    failed_login_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )
    locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
'''
    if "from datetime import" not in content:
        content = "from datetime import datetime\n" + content
    elif "import datetime" not in content:
        import re
        match = re.search(r"from datetime import ([^\n]+)", content)
        if match and "datetime" not in match.group(1).split(", "):
            replacement = match.group(1) + ", datetime"
            content = content.replace(match.group(0), "from datetime import " + replacement, 1)

    return content.replace(marker, marker + fields, 1)

def patch_config(content):
    if "max_failed_login_attempts" in content:
        return content

    marker = "    refresh_token_expire_days: int = 7"
    if marker not in content:
        raise RuntimeError("Configuration refresh_token_expire_days introuvable.")

    addition = '''
    max_failed_login_attempts: int = 5
    login_lockout_minutes: int = 15
'''
    return content.replace(marker, marker + "\n" + addition, 1)

def patch_exceptions(content):
    if "class AccountLockedError" in content:
        return content

    content += '''

class AccountLockedError(AccountNotActiveError):
    """Compte temporairement verrouillÃ© aprÃ¨s plusieurs Ã©checs de connexion."""
    pass
'''
    return content

patch_file("app/models/user.py", patch_user)
patch_file("app/core/config.py", patch_config)
patch_file("app/domain/identity/exceptions.py", patch_exceptions)
