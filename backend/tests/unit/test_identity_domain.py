
# Fichier : backend/tests/unit/test_identity_domain.py

import pytest

from app.domain.identity.exceptions import (
    IdentityDomainError,
    AccountAlreadyExistsError,
    AccountNotFoundError,
    AccountNotActiveError,
    EmailNotVerifiedError,
    InvalidCredentialsError,
    PasswordPolicyError,
)
from app.domain.identity.policies import IdentityPolicies
from app.models.user import UserStatus


class TestIdentityAuthenticationPolicy:

    @pytest.mark.parametrize(
        "status, verified, expected",
        [
            (UserStatus.ACTIVE, True, True),
            (UserStatus.ACTIVE, False, False),
            (UserStatus.PENDING, True, False),
            (UserStatus.SUSPENDED, True, False),
            (UserStatus.DISABLED, True, False),
            (UserStatus.PENDING, False, False),
        ],
    )
    def test_can_authenticate(self, status, verified, expected):
        assert (
            IdentityPolicies.can_authenticate(status, verified)
            is expected
        )


class TestIdentityActivationPolicy:

    @pytest.mark.parametrize(
        "status, expected",
        [
            (UserStatus.PENDING, True),
            (UserStatus.ACTIVE, False),
            (UserStatus.SUSPENDED, False),
            (UserStatus.DISABLED, False),
        ],
    )
    def test_can_activate(self, status, expected):
        assert IdentityPolicies.can_activate(status) is expected


class TestIdentitySuspensionPolicy:

    @pytest.mark.parametrize(
        "status, expected",
        [
            (UserStatus.ACTIVE, True),
            (UserStatus.PENDING, False),
            (UserStatus.SUSPENDED, False),
            (UserStatus.DISABLED, False),
        ],
    )
    def test_can_suspend(self, status, expected):
        assert IdentityPolicies.can_suspend(status) is expected


class TestIdentityDisablingPolicy:

    @pytest.mark.parametrize(
        "status, expected",
        [
            (UserStatus.PENDING, True),
            (UserStatus.ACTIVE, True),
            (UserStatus.SUSPENDED, True),
            (UserStatus.DISABLED, False),
        ],
    )
    def test_can_disable(self, status, expected):
        assert IdentityPolicies.can_disable(status) is expected


class TestIdentityExceptions:

    @pytest.mark.parametrize(
        "exception_class",
        [
            AccountAlreadyExistsError,
            AccountNotFoundError,
            AccountNotActiveError,
            EmailNotVerifiedError,
            InvalidCredentialsError,
            PasswordPolicyError,
        ],
    )
    def test_domain_exceptions_inherit_from_base(self, exception_class):
        assert issubclass(exception_class, IdentityDomainError)
