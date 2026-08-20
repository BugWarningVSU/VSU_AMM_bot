import unittest
from datetime import datetime, timedelta, timezone

from src.domain.entities.access_code import AccessCode
from src.domain.exceptions import (
    AccessCodeAlreadyUsedError,
    AccessCodeExpiredError,
    InvalidAccessCodeError,
)
from src.domain.value_objects.student_group import StudentGroup


class TestAccessCode(unittest.TestCase):
    def setUp(self) -> None:
        """Подготавливает общие данные перед каждым тестом."""

        self.created_at = datetime(
            2026,
            8,
            10,
            12,
            0,
            tzinfo=timezone.utc,
        )
        self.expires_at = self.created_at + timedelta(hours=1)

        self.group = StudentGroup(
            1,
            "ПМИ",
            "1",
        )

    def create_access_code(self, **changes) -> AccessCode:
        """Создаёт корректный AccessCode с возможностью заменить параметры."""

        parameters = {
            "code_hash": "valid-code-hash",
            "group": self.group,
            "created_by": 100,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
        }
        parameters.update(changes)

        return AccessCode(**parameters)

    def test_create_valid_access_code(self) -> None:
        code = self.create_access_code()

        self.assertIsNone(code.id)
        self.assertEqual(code.code_hash, "valid-code-hash")
        self.assertEqual(code.group, self.group)
        self.assertEqual(code.created_by, 100)
        self.assertEqual(code.created_at, self.created_at)
        self.assertEqual(code.expires_at, self.expires_at)
        self.assertIsNone(code.used_by)
        self.assertIsNone(code.used_at)

    def test_restore_access_code_with_id(self) -> None:
        code = self.create_access_code(access_code_id=5)

        self.assertEqual(code.id, 5)

    def test_restore_used_access_code(self) -> None:
        used_at = self.created_at + timedelta(minutes=20)

        code = self.create_access_code(
            access_code_id=5,
            used_by=200,
            used_at=used_at,
        )

        self.assertEqual(code.used_by, 200)
        self.assertEqual(code.used_at, used_at)
        self.assertFalse(code.is_available(used_at))

    def test_empty_hash_is_invalid(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(code_hash="")

    def test_hash_containing_only_spaces_is_invalid(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(code_hash="   ")

    def test_hash_with_external_spaces_is_invalid(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(code_hash=" hash-value ")

    def test_non_string_hash_is_invalid(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(code_hash=123)

    def test_invalid_group_is_rejected(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(group="ПМИ-1")

    def test_invalid_created_by_is_rejected(self) -> None:
        invalid_values = (0, -1, True, None, "100")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(InvalidAccessCodeError):
                    self.create_access_code(created_by=value)

    def test_invalid_access_code_id_is_rejected(self) -> None:
        invalid_values = (0, -1, True, "5")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(InvalidAccessCodeError):
                    self.create_access_code(access_code_id=value)

    def test_expiration_must_be_later_than_creation(self) -> None:
        invalid_expiration_dates = (
            self.created_at,
            self.created_at - timedelta(seconds=1),
        )

        for expires_at in invalid_expiration_dates:
            with self.subTest(expires_at=expires_at):
                with self.assertRaises(InvalidAccessCodeError):
                    self.create_access_code(expires_at=expires_at)

    def test_naive_dates_are_rejected(self) -> None:
        naive_created_at = datetime(2026, 8, 10, 12, 0)
        naive_expires_at = datetime(2026, 8, 10, 13, 0)

        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(created_at=naive_created_at)

        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(expires_at=naive_expires_at)

    def test_used_by_and_used_at_must_be_filled_together(self) -> None:
        used_at = self.created_at + timedelta(minutes=10)

        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(
                used_by=200,
                used_at=None,
            )

        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(
                used_by=None,
                used_at=used_at,
            )

    def test_used_at_cannot_be_before_creation(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(
                used_by=200,
                used_at=self.created_at - timedelta(seconds=1),
            )

    def test_used_at_must_be_before_expiration(self) -> None:
        with self.assertRaises(InvalidAccessCodeError):
            self.create_access_code(
                used_by=200,
                used_at=self.expires_at,
            )

    def test_new_code_is_available_during_active_period(self) -> None:
        code = self.create_access_code()
        now = self.created_at + timedelta(minutes=30)

        self.assertTrue(code.is_available(now))

    def test_code_is_not_available_before_creation(self) -> None:
        code = self.create_access_code()
        now = self.created_at - timedelta(seconds=1)

        self.assertFalse(code.is_available(now))

    def test_code_is_not_available_at_expiration(self) -> None:
        code = self.create_access_code()

        self.assertFalse(code.is_available(self.expires_at))

    def test_mark_used_changes_code_state(self) -> None:
        code = self.create_access_code()
        used_at = self.created_at + timedelta(minutes=20)

        code.mark_used(
            user_id=200,
            now=used_at,
        )

        self.assertEqual(code.used_by, 200)
        self.assertEqual(code.used_at, used_at)
        self.assertFalse(code.is_available(used_at))

    def test_code_cannot_be_used_twice(self) -> None:
        code = self.create_access_code()
        first_used_at = self.created_at + timedelta(minutes=10)
        second_used_at = self.created_at + timedelta(minutes=20)

        code.mark_used(
            user_id=200,
            now=first_used_at,
        )

        with self.assertRaises(AccessCodeAlreadyUsedError):
            code.mark_used(
                user_id=300,
                now=second_used_at,
            )

        # После ошибки сохраняются данные первого пользователя.
        self.assertEqual(code.used_by, 200)
        self.assertEqual(code.used_at, first_used_at)

    def test_expired_code_cannot_be_used(self) -> None:
        code = self.create_access_code()

        with self.assertRaises(AccessCodeExpiredError):
            code.mark_used(
                user_id=200,
                now=self.expires_at,
            )

        # При ошибке состояние кода не изменяется.
        self.assertIsNone(code.used_by)
        self.assertIsNone(code.used_at)

    def test_code_cannot_be_used_before_creation(self) -> None:
        code = self.create_access_code()
        now = self.created_at - timedelta(seconds=1)

        with self.assertRaises(InvalidAccessCodeError):
            code.mark_used(
                user_id=200,
                now=now,
            )

        self.assertIsNone(code.used_by)
        self.assertIsNone(code.used_at)

    def test_invalid_user_id_is_rejected_by_mark_used(self) -> None:
        invalid_values = (0, -1, True, None, "200")

        for value in invalid_values:
            with self.subTest(value=value):
                code = self.create_access_code()

                with self.assertRaises(InvalidAccessCodeError):
                    code.mark_used(
                        user_id=value,
                        now=self.created_at,
                    )

                self.assertIsNone(code.used_by)
                self.assertIsNone(code.used_at)

    def test_is_available_rejects_naive_datetime(self) -> None:
        code = self.create_access_code()
        naive_now = datetime(2026, 8, 10, 12, 30)

        with self.assertRaises(InvalidAccessCodeError):
            code.is_available(naive_now)


if __name__ == "__main__":
    unittest.main()