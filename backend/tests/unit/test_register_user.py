
# Fichier : backend/tests/unit/test_register_user.py

from unittest.mock import MagicMock, patch

import pytest

from app.domain.identity.exceptions import AccountAlreadyExistsError
from app.domain.identity.use_cases import RegisterUser
from app.models.user import UserStatus


@pytest.fixture
def user_service_mock():
    return MagicMock()


@pytest.fixture
def db_session():
    return MagicMock()


class TestRegisterUser:

    @patch("app.domain.identity.use_cases.register_user.hash_password")
    def test_register_user_success(
        self,
        mock_hash_password,
        user_service_mock,
        db_session,
    ):
        mock_hash_password.return_value = "argon2_hashed_password"

        expected_user = MagicMock()
        user_service_mock.email_exists.return_value = False
        user_service_mock.create.return_value = expected_user

        use_case = RegisterUser()
        use_case.user_service = user_service_mock

        result = use_case.execute(
            db_session,
            email="  TEST@EXAMPLE.COM ",
            password="StrongPassword123!",
            first_name=" Abdallah ",
            last_name=" Houmadi ",
            phone_number="+2691234567",
        )

        mock_hash_password.assert_called_once_with(
            "StrongPassword123!"
        )

        user_service_mock.email_exists.assert_called_once_with(
            db_session,
            "test@example.com",
        )

        user_service_mock.create.assert_called_once_with(
            db_session,
            obj_in={
                "email": "test@example.com",
                "password_hash": "argon2_hashed_password",
                "first_name": "Abdallah",
                "last_name": "Houmadi",
                "phone_number": "+2691234567",
                "status": UserStatus.PENDING,
                "is_email_verified": False,
                "is_totp_enabled": False,
            },
        )

        assert result is expected_user

    def test_register_user_with_existing_email(
        self,
        user_service_mock,
        db_session,
    ):
        user_service_mock.email_exists.return_value = True

        use_case = RegisterUser()
        use_case.user_service = user_service_mock

        with pytest.raises(AccountAlreadyExistsError):
            use_case.execute(
                db_session,
                email="existing@example.com",
                password="StrongPassword123!",
                first_name="Abdallah",
                last_name="Houmadi",
            )

        user_service_mock.create.assert_not_called()

    @patch("app.domain.identity.use_cases.register_user.hash_password")
    def test_register_user_without_phone_number(
        self,
        mock_hash_password,
        user_service_mock,
        db_session,
    ):
        mock_hash_password.return_value = "hashed_password"
        user_service_mock.email_exists.return_value = False

        expected_user = MagicMock()
        user_service_mock.create.return_value = expected_user

        use_case = RegisterUser()
        use_case.user_service = user_service_mock

        result = use_case.execute(
            db_session,
            email="user@example.com",
            password="StrongPassword123!",
            first_name="Abdallah",
            last_name="Houmadi",
        )

        created_data = user_service_mock.create.call_args.kwargs["obj_in"]

        assert created_data["phone_number"] is None
        assert created_data["status"] == UserStatus.PENDING
        assert created_data["is_email_verified"] is False
        assert result is expected_user

    def test_register_user_does_not_hash_password_when_email_exists(
        self,
        user_service_mock,
        db_session,
    ):
        user_service_mock.email_exists.return_value = True

        use_case = RegisterUser()
        use_case.user_service = user_service_mock

        with patch(
            "app.domain.identity.use_cases.register_user.hash_password"
        ) as mock_hash_password:

            with pytest.raises(AccountAlreadyExistsError):
                use_case.execute(
                    db_session,
                    email="existing@example.com",
                    password="StrongPassword123!",
                    first_name="Abdallah",
                    last_name="Houmadi",
                )

            mock_hash_password.assert_not_called()
