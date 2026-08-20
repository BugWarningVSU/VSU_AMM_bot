import os
import unittest
from datetime import datetime, timedelta, timezone

import psycopg

from src.adapters.output.postgres.repositories.access_code_repository import (
    PostgresAccessCodeRepository,
)
from src.adapters.output.postgres.repositories.user_repository import (
    PostgresUserRepository,
)
from src.application.exceptions import AccessCodeNotFoundError
from src.domain.entities.access_code import AccessCode
from src.domain.entities.user import User
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


@unittest.skipUnless(
    TEST_DATABASE_URL,
    "TEST_DATABASE_URL is not configured",
)
class TestPostgresAccessCodeRepository(
    unittest.TestCase
):
    def setUp(self) -> None:
        self.connection = psycopg.connect(
            TEST_DATABASE_URL
        )
        self.user_repository = PostgresUserRepository(
            self.connection
        )
        self.access_code_repository = (
            PostgresAccessCodeRepository(
                self.connection
            )
        )

        self.now = datetime(
            2026,
            8,
            11,
            12,
            0,
            tzinfo=timezone.utc,
        )
        self.group = StudentGroup(
            1,
            "ПМИ",
            "1",
        )

        self.creator = User(
            chat_id=910000001,
            username="code_creator",
            role=Role.ELDER,
            group=self.group,
            subgroup=1,
        )
        self.user_repository.add(self.creator)

    def tearDown(self) -> None:
        self.connection.rollback()
        self.connection.close()

    def create_access_code(
        self,
        code_hash: str = "a" * 64,
    ) -> AccessCode:
        return AccessCode(
            code_hash=code_hash,
            group=self.group,
            created_by=self.creator.chat_id,
            created_at=self.now,
            expires_at=(
                self.now + timedelta(hours=24)
            ),
        )

    def test_missing_code_returns_none(self) -> None:
        access_code = (
            self.access_code_repository.get_by_hash(
                "f" * 64
            )
        )

        self.assertIsNone(access_code)

    def test_exists_by_hash(self) -> None:
        access_code = self.create_access_code()

        self.assertFalse(
            self.access_code_repository.exists_by_hash(
                access_code.code_hash
            )
        )

        self.access_code_repository.add(access_code)

        self.assertTrue(
            self.access_code_repository.exists_by_hash(
                access_code.code_hash
            )
        )

    def test_add_and_get_access_code(self) -> None:
        access_code = self.create_access_code()

        self.access_code_repository.add(access_code)

        restored_code = (
            self.access_code_repository.get_by_hash(
                access_code.code_hash
            )
        )

        self.assertIsNotNone(restored_code)
        self.assertIsNotNone(restored_code.id)
        self.assertEqual(
            restored_code.code_hash,
            access_code.code_hash,
        )
        self.assertEqual(
            restored_code.group,
            self.group,
        )
        self.assertEqual(
            restored_code.created_by,
            self.creator.chat_id,
        )
        self.assertEqual(
            restored_code.created_at,
            self.now,
        )
        self.assertEqual(
            restored_code.expires_at,
            self.now + timedelta(hours=24),
        )
        self.assertIsNone(restored_code.used_by)
        self.assertIsNone(restored_code.used_at)

    def test_mark_code_as_used_and_update(self) -> None:
        student = User(
            chat_id=910000002,
            username="code_user",
            role=Role.STUDENT,
            group=self.group,
            subgroup=2,
        )
        self.user_repository.add(student)

        access_code = self.create_access_code()
        self.access_code_repository.add(access_code)

        restored_code = (
            self.access_code_repository.get_by_hash(
                access_code.code_hash
            )
        )
        self.assertIsNotNone(restored_code)

        used_at = self.now + timedelta(hours=1)
        restored_code.mark_used(
            user_id=student.chat_id,
            now=used_at,
        )

        self.access_code_repository.update(
            restored_code
        )

        updated_code = (
            self.access_code_repository.get_by_hash(
                access_code.code_hash
            )
        )

        self.assertIsNotNone(updated_code)
        self.assertEqual(
            updated_code.used_by,
            student.chat_id,
        )
        self.assertEqual(
            updated_code.used_at,
            used_at,
        )

    def test_update_code_without_id_is_rejected(
        self,
    ) -> None:
        access_code = self.create_access_code()

        with self.assertRaises(ValueError):
            self.access_code_repository.update(
                access_code
            )

    def test_update_missing_code_is_rejected(
        self,
    ) -> None:
        access_code = AccessCode(
            access_code_id=999999999,
            code_hash="b" * 64,
            group=self.group,
            created_by=self.creator.chat_id,
            created_at=self.now,
            expires_at=(
                self.now + timedelta(hours=24)
            ),
        )

        with self.assertRaises(
            AccessCodeNotFoundError
        ):
            self.access_code_repository.update(
                access_code
            )


if __name__ == "__main__":
    unittest.main()