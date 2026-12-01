
# Fichier : backend/tests/unit/test_identity_use_cases.py

from unittest.mock import MagicMock

import pytest

from app.domain.identity.exceptions import (
    AccountNotFoundError,
    InvalidAccountTransitionError,
)
from app.domain.identity.use_cases import (
    ActivateAccount,
    SuspendAccount,
    DisableAccount,
)
from app.models.user import UserStatus


@pytest.fixture
def user_service_mock():
    return MagicMock()


@pytest.fixture
def fake_user():
    user = MagicMock()
    user.id = "user-123"
    user.status = UserStatus.PENDING
    return user


class TestActivateAccount:

    def test_activate_pending_account(
        self,
        user_service_mock,
        fake_user,
    ):
        fake_user.status = UserStatus.PENDING

        use_case = ActivateAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user
        user_service_mock.update.return_value = fake_user

        result = use_case.execute(MagicMock(), "user-123")

        user_service_mock.get_by_id.assert_called_once_with(
            user_service_mock.update.call_args.args[0],
            "user-123",
        )

        user_service_mock.update.assert_called_once_with(
            user_service_mock.update.call_args.args[0],
            db_obj=fake_user,
            obj_in={"status": UserStatus.ACTIVE},
        )

        assert result == fake_user

    def test_activate_nonexistent_account(self, user_service_mock):
        use_case = ActivateAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = None

        with pytest.raises(AccountNotFoundError):
            use_case.execute(MagicMock(), "unknown-user")

        user_service_mock.update.assert_not_called()

    @pytest.mark.parametrize(
        "status",
        [
            UserStatus.ACTIVE,
            UserStatus.SUSPENDED,
            UserStatus.DISABLED,
        ],
    )
    def test_activate_account_with_invalid_status(
        self,
        user_service_mock,
        fake_user,
        status,
    ):
        fake_user.status = status

        use_case = ActivateAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user

        with pytest.raises(InvalidAccountTransitionError):
            use_case.execute(MagicMock(), "user-123")

        user_service_mock.update.assert_not_called()


class TestSuspendAccount:

    def test_suspend_active_account(
        self,
        user_service_mock,
        fake_user,
    ):
        fake_user.status = UserStatus.ACTIVE

        use_case = SuspendAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user
        user_service_mock.update.return_value = fake_user

        db = MagicMock()
        result = use_case.execute(db, "user-123")

        user_service_mock.get_by_id.assert_called_once_with(
            db,
            "user-123",
        )

        user_service_mock.update.assert_called_once_with(
            db,
            db_obj=fake_user,
            obj_in={"status": UserStatus.SUSPENDED},
        )

        assert result == fake_user

    def test_suspend_nonexistent_account(self, user_service_mock):
        use_case = SuspendAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = None

        with pytest.raises(AccountNotFoundError):
            use_case.execute(MagicMock(), "unknown-user")

        user_service_mock.update.assert_not_called()

    @pytest.mark.parametrize(
        "status",
        [
            UserStatus.PENDING,
            UserStatus.SUSPENDED,
            UserStatus.DISABLED,
        ],
    )
    def test_suspend_account_with_invalid_status(
        self,
        user_service_mock,
        fake_user,
        status,
    ):
        fake_user.status = status

        use_case = SuspendAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user

        with pytest.raises(InvalidAccountTransitionError):
            use_case.execute(MagicMock(), "user-123")

        user_service_mock.update.assert_not_called()


class TestDisableAccount:

    @pytest.mark.parametrize(
        "status",
        [
            UserStatus.PENDING,
            UserStatus.ACTIVE,
            UserStatus.SUSPENDED,
        ],
    )
    def test_disable_account(
        self,
        user_service_mock,
        fake_user,
        status,
    ):
        fake_user.status = status

        use_case = DisableAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user
        user_service_mock.update.return_value = fake_user

        db = MagicMock()
        result = use_case.execute(db, "user-123")

        user_service_mock.get_by_id.assert_called_once_with(
            db,
            "user-123",
        )

        user_service_mock.update.assert_called_once_with(
            db,
            db_obj=fake_user,
            obj_in={"status": UserStatus.DISABLED},
        )

        assert result == fake_user

    def test_disable_nonexistent_account(self, user_service_mock):
        use_case = DisableAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = None

        with pytest.raises(AccountNotFoundError):
            use_case.execute(MagicMock(), "unknown-user")

        user_service_mock.update.assert_not_called()

    def test_disable_already_disabled_account(
        self,
        user_service_mock,
        fake_user,
    ):
        fake_user.status = UserStatus.DISABLED

        use_case = DisableAccount()
        use_case.user_service = user_service_mock

        user_service_mock.get_by_id.return_value = fake_user

        with pytest.raises(InvalidAccountTransitionError):
            use_case.execute(MagicMock(), "user-123")

        user_service_mock.update.assert_not_called()
