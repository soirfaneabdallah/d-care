
# Fichier : backend/tests/unit/test_email_verification.py

import hashlib

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    EmailAlreadyVerifiedError,
    ExpiredEmailVerificationTokenError,
    InvalidEmailVerificationTokenError,
)
from app.domain.identity.use_cases.generate_email_verification import (
    GenerateEmailVerification,
)
from app.domain.identity.use_cases.verify_email import VerifyEmail


def make_user(
    *,
    user_id="user-123",
    verified=False,
    status="pending",
):
    return SimpleNamespace(
        id=user_id,
        is_email_verified=verified,
        status=status,
    )


def make_token(
    *,
    token_id="token-123",
    user_id="user-123",
    expires_at=None,
    used_at=None,
    revoked_at=None,
):
    return SimpleNamespace(
        id=token_id,
        user_id=user_id,
        token_hash="stored-hash",
        expires_at=expires_at or (
            datetime.now(timezone.utc) + timedelta(minutes=30)
        ),
        used_at=used_at,
        revoked_at=revoked_at,
    )


# ============================================================
# GENERATE EMAIL VERIFICATION
# ============================================================

@patch(
    "app.domain.identity.use_cases.generate_email_verification."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.generate_email_verification.UserService"
)
def test_generate_email_verification_success(
    user_service_class,
    repository_class,
):
    db = MagicMock()
    user = make_user()

    user_service_class.return_value.get_by_id_for_update.return_value = user

    repository = repository_class.return_value

    use_case = GenerateEmailVerification()

    raw_token = use_case.execute(db, user.id)

    assert isinstance(raw_token, str)
    assert len(raw_token) > 20

    repository.revoke_active_for_user.assert_called_once()
    repository.add.assert_called_once()
    db.commit.assert_called_once()

    stored_token = repository.add.call_args.args[1]

    assert stored_token.user_id == user.id
    assert stored_token.token_hash == hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    assert stored_token.token_hash != raw_token


@patch(
    "app.domain.identity.use_cases.generate_email_verification."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.generate_email_verification.UserService"
)
def test_generate_email_verification_user_not_found(
    user_service_class,
    repository_class,
):
    db = MagicMock()
    user_service_class.return_value.get_by_id_for_update.return_value = None

    use_case = GenerateEmailVerification()

    with pytest.raises(AccountNotFoundError):
        use_case.execute(db, "unknown-user")

    repository_class.return_value.add.assert_not_called()
    db.commit.assert_not_called()


@patch(
    "app.domain.identity.use_cases.generate_email_verification."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.generate_email_verification.UserService"
)
def test_generate_email_verification_already_verified(
    user_service_class,
    repository_class,
):
    db = MagicMock()

    user_service_class.return_value.get_by_id_for_update.return_value = make_user(
        verified=True
    )

    use_case = GenerateEmailVerification()

    with pytest.raises(EmailAlreadyVerifiedError):
        use_case.execute(db, "user-123")

    repository_class.return_value.add.assert_not_called()
    db.commit.assert_not_called()


@patch(
    "app.domain.identity.use_cases.generate_email_verification."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.generate_email_verification.UserService"
)
def test_generate_email_verification_rejects_invalid_duration(
    user_service_class,
    repository_class,
):
    use_case = GenerateEmailVerification()

    with pytest.raises(ValueError):
        use_case.execute(
            MagicMock(),
            "user-123",
            expires_in_minutes=0,
        )

    user_service_class.return_value.get_by_id_for_update.assert_not_called()
    repository_class.return_value.add.assert_not_called()


# ============================================================
# VERIFY EMAIL
# ============================================================

@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.verify_email.UserService"
)
def test_verify_email_success(
    user_service_class,
    repository_class,
):
    db = MagicMock()
    raw_token = "valid-random-token"

    user = make_user(status="pending")
    token = make_token()

    repository = repository_class.return_value

    user_service_class.return_value.get_by_id.return_value = user
    repository.get_by_hash.return_value = token
    repository.consume_if_active.return_value = True

    use_case = VerifyEmail()

    result = use_case.execute(db, raw_token)

    expected_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    repository.get_by_hash.assert_called_once_with(
        db,
        expected_hash,
    )

    repository.consume_if_active.assert_called_once()

    consume_args = repository.consume_if_active.call_args.args

    assert consume_args[0] is db
    assert consume_args[1] == token.id
    assert isinstance(consume_args[2], datetime)

    assert result is user
    assert user.is_email_verified is True

    # La vérification ne doit pas activer automatiquement le compte.
    assert user.status == "pending"

    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(user)


@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
def test_verify_email_rejects_empty_token(repository_class):
    db = MagicMock()
    use_case = VerifyEmail()

    with pytest.raises(InvalidEmailVerificationTokenError):
        use_case.execute(db, "")

    repository_class.return_value.get_by_hash.assert_not_called()
    db.commit.assert_not_called()


@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.verify_email.UserService"
)
def test_verify_email_rejects_unknown_token(
    user_service_class,
    repository_class,
):
    db = MagicMock()

    repository_class.return_value.get_by_hash.return_value = None

    use_case = VerifyEmail()

    with pytest.raises(InvalidEmailVerificationTokenError):
        use_case.execute(db, "unknown-token")

    user_service_class.return_value.get_by_id.assert_not_called()
    db.rollback.assert_called_once()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    "token_state",
    [
        {"used_at": datetime.now(timezone.utc)},
        {"revoked_at": datetime.now(timezone.utc)},
    ],
)
@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
def test_verify_email_rejects_used_or_revoked_token(
    repository_class,
    token_state,
):
    db = MagicMock()

    token = make_token(**token_state)
    repository_class.return_value.get_by_hash.return_value = token

    use_case = VerifyEmail()

    with pytest.raises(InvalidEmailVerificationTokenError):
        use_case.execute(db, "previous-token")

    db.commit.assert_not_called()
    db.rollback.assert_called_once()


@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
def test_verify_email_rejects_expired_token(repository_class):
    db = MagicMock()

    token = make_token(
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=1)
    )

    repository_class.return_value.get_by_hash.return_value = token

    use_case = VerifyEmail()

    with pytest.raises(ExpiredEmailVerificationTokenError):
        use_case.execute(db, "expired-token")

    db.commit.assert_not_called()
    db.rollback.assert_called_once()


@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.verify_email.UserService"
)
def test_verify_email_user_not_found(
    user_service_class,
    repository_class,
):
    db = MagicMock()

    token = make_token()
    repository_class.return_value.get_by_hash.return_value = token
    user_service_class.return_value.get_by_id.return_value = None

    use_case = VerifyEmail()

    with pytest.raises(AccountNotFoundError):
        use_case.execute(db, "valid-token")

    db.commit.assert_not_called()
    db.rollback.assert_called_once()


@patch(
    "app.domain.identity.use_cases.verify_email."
    "EmailVerificationTokenRepository"
)
@patch(
    "app.domain.identity.use_cases.verify_email.UserService"
)
def test_verify_email_rejects_token_already_consumed(
    user_service_class,
    repository_class,
):
    db = MagicMock()

    token = make_token()
    user = make_user()

    repository = repository_class.return_value

    repository.get_by_hash.return_value = token
    repository.consume_if_active.return_value = False

    user_service_class.return_value.get_by_id.return_value = user

    use_case = VerifyEmail()

    with pytest.raises(InvalidEmailVerificationTokenError):
        use_case.execute(db, "valid-token")

    assert user.is_email_verified is False

    repository.consume_if_active.assert_called_once()
    db.commit.assert_not_called()
    db.rollback.assert_called_once()

