
# ============================================================
# Fichier : backend/app/core/permissions.py
# Description : Gestion des permissions et autorisations
# ============================================================

from enum import Enum
from collections.abc import Iterable

from fastapi import HTTPException, status


class Permission(str, Enum):
    """Permissions fonctionnelles de D-CARE."""

    # Gestion des comptes
    USERS_CREATE = "users:create"
    USERS_READ = "users:read"
    USERS_UPDATE = "users:update"
    USERS_DISABLE = "users:disable"

    # Gestion des établissements
    ORGANIZATIONS_CREATE = "organizations:create"
    ORGANIZATIONS_READ = "organizations:read"
    ORGANIZATIONS_UPDATE = "organizations:update"
    ORGANIZATIONS_MANAGE_USERS = "organizations:manage_users"

    # Gestion des professionnels
    PROFESSIONALS_CREATE = "professionals:create"
    PROFESSIONALS_READ = "professionals:read"
    PROFESSIONALS_UPDATE = "professionals:update"
    PROFESSIONALS_VERIFY = "professionals:verify"

    # Gestion des patients
    PATIENTS_CREATE = "patients:create"
    PATIENTS_READ = "patients:read"
    PATIENTS_UPDATE = "patients:update"

    # Dossiers médicaux
    MEDICAL_RECORDS_CREATE = "medical_records:create"
    MEDICAL_RECORDS_READ = "medical_records:read"
    MEDICAL_RECORDS_UPDATE = "medical_records:update"

    # Rendez-vous
    APPOINTMENTS_CREATE = "appointments:create"
    APPOINTMENTS_READ = "appointments:read"
    APPOINTMENTS_UPDATE = "appointments:update"

    # Recherche
    RESEARCH_CONSENT_MANAGE = "research_consent:manage"
    RESEARCH_DATA_ACCESS = "research_data:access"


def has_permission(
    granted_permissions: Iterable[str],
    required_permission: Permission | str,
) -> bool:
    """
    Vérifie si une permission précise est présente.

    Aucun privilège implicite n'est accordé à un rôle.
    """

    required_value = (
        required_permission.value
        if isinstance(required_permission, Permission)
        else required_permission
    )

    return required_value in set(granted_permissions)


def require_permission(
    granted_permissions: Iterable[str],
    required_permission: Permission | str,
) -> None:
    """
    Refuse l'opération si la permission requise est absente.

    Cette fonction doit être appelée côté serveur, après
    authentification de l'utilisateur.
    """

    if not has_permission(
        granted_permissions,
        required_permission,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous n'êtes pas autorisé à effectuer cette opération.",
        )
