
# ============================================================
# Fichier : backend/tests/unit/test_permissions.py
# Description : Tests unitaires des permissions D-CARE
# ============================================================

import pytest

from fastapi import HTTPException

from app.core.permissions import (
    Permission,
    has_permission,
    require_permission,
)


class TestHasPermission:

    def test_user_has_required_permission(self):
        permissions = [
            Permission.PATIENTS_READ.value,
            Permission.PATIENTS_CREATE.value,
        ]

        assert has_permission(
            permissions,
            Permission.PATIENTS_READ,
        ) is True

    def test_user_does_not_have_required_permission(self):
        permissions = [
            Permission.PATIENTS_READ.value,
        ]

        assert has_permission(
            permissions,
            Permission.PATIENTS_UPDATE,
        ) is False

    def test_empty_permissions_returns_false(self):
        assert has_permission(
            [],
            Permission.PATIENTS_READ,
        ) is False

    def test_string_permission_is_supported(self):
        permissions = ["patients:read"]

        assert has_permission(
            permissions,
            "patients:read",
        ) is True

    def test_permission_is_not_inferred_from_role(self):
        # Aucun privilège implicite n'est accordé à un rôle.
        permissions = []

        assert has_permission(
            permissions,
            Permission.MEDICAL_RECORDS_READ,
        ) is False


class TestRequirePermission:

    def test_authorized_operation_is_allowed(self):
        permissions = [
            Permission.PATIENTS_READ.value,
        ]

        require_permission(
            permissions,
            Permission.PATIENTS_READ,
        )

    def test_unauthorized_operation_is_rejected(self):
        permissions = [
            Permission.PATIENTS_READ.value,
        ]

        with pytest.raises(HTTPException) as exc_info:
            require_permission(
                permissions,
                Permission.PATIENTS_UPDATE,
            )

        assert exc_info.value.status_code == 403

    def test_error_message_is_returned(self):
        with pytest.raises(HTTPException) as exc_info:
            require_permission(
                [],
                Permission.MEDICAL_RECORDS_READ,
            )

        assert "autorisé" in exc_info.value.detail
