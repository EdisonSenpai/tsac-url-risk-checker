import pytest

from app.auth import (
    is_valid_email,
    is_strong_password,
    is_valid_role,
    hash_password,
    verify_password,
)


class TestEmailValidation:
    def test_valid_email_is_accepted(self):
        assert is_valid_email("user@test.com") is True

    def test_email_with_subdomain_is_accepted(self):
        assert is_valid_email("user@mail.test.com") is True

    def test_email_without_at_is_rejected(self):
        assert is_valid_email("usertest.com") is False

    def test_email_without_domain_is_rejected(self):
        assert is_valid_email("user@") is False

    def test_email_without_extension_is_rejected(self):
        assert is_valid_email("user@test") is False

    def test_empty_email_is_rejected(self):
        assert is_valid_email("") is False


class TestPasswordValidation:
    def test_strong_password_is_accepted(self):
        assert is_strong_password("User123!") is True

    def test_password_shorter_than_8_characters_is_rejected(self):
        assert is_strong_password("Us1!") is False

    def test_password_exactly_8_characters_valid_is_accepted(self):
        assert is_strong_password("User123!") is True

    def test_password_without_uppercase_is_rejected(self):
        assert is_strong_password("user123!") is False

    def test_password_without_lowercase_is_rejected(self):
        assert is_strong_password("USER123!") is False

    def test_password_without_digit_is_rejected(self):
        assert is_strong_password("UserTest!") is False

    def test_password_without_special_character_is_rejected(self):
        assert is_strong_password("User1234") is False

    def test_empty_password_is_rejected(self):
        assert is_strong_password("") is False

    def test_password_longer_than_72_bytes_is_rejected(self):
        long_password = "A" * 70 + "a1!"
        assert is_strong_password(long_password) is False


class TestRoleValidation:
    def test_user_role_is_accepted(self):
        assert is_valid_role("user") is True

    def test_admin_role_is_accepted(self):
        assert is_valid_role("admin") is True

    def test_invalid_role_is_rejected(self):
        assert is_valid_role("manager") is False

    def test_empty_role_is_rejected(self):
        assert is_valid_role("") is False


class TestPasswordHashing:
    def test_password_hash_is_not_equal_to_plain_password(self):
        plain_password = "User123!"
        password_hash = hash_password(plain_password)

        assert password_hash != plain_password

    def test_correct_password_matches_hash(self):
        plain_password = "User123!"
        password_hash = hash_password(plain_password)

        assert verify_password(plain_password, password_hash) is True

    def test_wrong_password_does_not_match_hash(self):
        plain_password = "User123!"
        wrong_password = "Wrong123!"
        password_hash = hash_password(plain_password)

        assert verify_password(wrong_password, password_hash) is False