import os
import unittest

import psycopg

from src.adapters.output.postgres.repositories.user_repository import (
    PostgresUserRepository,
)
from src.application.exceptions import UserNotFoundError
from src.domain.entities.user import User
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


@unittest.skipUnless(
    TEST_DATABASE_URL,
    "TEST_DATABASE_URL is not configured",
)
class TestPostgresUserRepository(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = psycopg.connect(
            TEST_DATABASE_URL
        )
        self.repository = PostgresUserRepository(
            self.connection
        )

    def tearDown(self) -> None:
        self.connection.rollback()
        self.connection.close()

    def test_missing_user_returns_none(self) -> None:
        user = self.repository.get_by_chat_id(
            900000001
        )

        self.assertIsNone(user)

    def test_add_and_get_guest(self) -> None:
        guest = User(
            chat_id=900000002,
            username="test_guest",
            role=Role.GUEST,
        )

        self.repository.add(guest)

        restored_user = self.repository.get_by_chat_id(
            guest.chat_id
        )

        self.assertIsNotNone(restored_user)
        self.assertEqual(
            restored_user.chat_id,
            guest.chat_id,
        )
        self.assertEqual(
            restored_user.username,
            "test_guest",
        )
        self.assertIs(
            restored_user.role,
            Role.GUEST,
        )
        self.assertIsNone(restored_user.group)
        self.assertIsNone(restored_user.subgroup)

    def test_add_and_get_student(self) -> None:
        group = StudentGroup(
            1,
            "ПМИ",
            "1",
        )
        student = User(
            chat_id=900000003,
            username="test_student",
            role=Role.STUDENT,
            group=group,
            subgroup=2,
            newsletter_enabled=False,
        )

        self.repository.add(student)

        restored_user = self.repository.get_by_chat_id(
            student.chat_id
        )

        self.assertIsNotNone(restored_user)
        self.assertIs(
            restored_user.role,
            Role.STUDENT,
        )
        self.assertEqual(
            restored_user.group,
            group,
        )
        self.assertEqual(
            restored_user.subgroup,
            2,
        )
        self.assertFalse(
            restored_user.newsletter_enabled
        )

    def test_update_guest_to_student(self) -> None:
        guest = User(
            chat_id=900000004,
            username="old_name",
            role=Role.GUEST,
        )
        self.repository.add(guest)

        group = StudentGroup(
            2,
            "ФИИТ",
            "3",
        )
        guest.change_role(
            new_role=Role.STUDENT,
            group=group,
            subgroup=1,
        )
        guest.change_username("new_name")

        self.repository.update(guest)

        restored_user = self.repository.get_by_chat_id(
            guest.chat_id
        )

        self.assertIsNotNone(restored_user)
        self.assertEqual(
            restored_user.username,
            "new_name",
        )
        self.assertIs(
            restored_user.role,
            Role.STUDENT,
        )
        self.assertEqual(
            restored_user.group,
            group,
        )
        self.assertEqual(
            restored_user.subgroup,
            1,
        )

    def test_update_missing_user_is_rejected(self) -> None:
        user = User(
            chat_id=900000005,
            username=None,
            role=Role.GUEST,
        )

        with self.assertRaises(UserNotFoundError):
            self.repository.update(user)


if __name__ == "__main__":
    unittest.main()