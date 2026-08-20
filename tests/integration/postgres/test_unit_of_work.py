import os
import unittest

import psycopg

from src.adapters.output.postgres.unit_of_work import (
    PostgresUnitOfWork,
)
from src.domain.entities.user import User
from src.domain.value_objects.role import Role


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

TEST_CHAT_ID_START = 920000001
TEST_CHAT_ID_END = 920000004


@unittest.skipUnless(
    TEST_DATABASE_URL,
    "TEST_DATABASE_URL is not configured",
)
class TestPostgresUnitOfWork(unittest.TestCase):
    def create_unit_of_work(
        self,
    ) -> PostgresUnitOfWork:
        return PostgresUnitOfWork(
            connection_factory=lambda: psycopg.connect(
                TEST_DATABASE_URL
            )
        )

    def tearDown(self) -> None:
        # Удаляем данные теста, который проверяет commit.
        with psycopg.connect(
            TEST_DATABASE_URL,
            autocommit=True,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM users
                    WHERE chat_id BETWEEN %s AND %s
                    """,
                    (
                        TEST_CHAT_ID_START,
                        TEST_CHAT_ID_END,
                    ),
                )

    def user_exists(
        self,
        chat_id: int,
    ) -> bool:
        with psycopg.connect(
            TEST_DATABASE_URL,
            autocommit=True,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1
                        FROM users
                        WHERE chat_id = %s
                    )
                    """,
                    (chat_id,),
                )
                row = cursor.fetchone()

        return bool(row[0])

    def test_repositories_are_unavailable_outside_context(
        self,
    ) -> None:
        unit_of_work = self.create_unit_of_work()

        with self.assertRaises(RuntimeError):
            _ = unit_of_work.users

        with self.assertRaises(RuntimeError):
            _ = unit_of_work.access_codes

    def test_commit_persists_changes(self) -> None:
        chat_id = 920000001
        unit_of_work = self.create_unit_of_work()

        with unit_of_work:
            unit_of_work.users.add(
                User(
                    chat_id=chat_id,
                    username="committed_user",
                    role=Role.GUEST,
                )
            )
            unit_of_work.commit()

        self.assertTrue(
            self.user_exists(chat_id)
        )

    def test_exit_without_commit_rolls_back_changes(
        self,
    ) -> None:
        chat_id = 920000002
        unit_of_work = self.create_unit_of_work()

        with unit_of_work:
            unit_of_work.users.add(
                User(
                    chat_id=chat_id,
                    username="rolled_back_user",
                    role=Role.GUEST,
                )
            )

        self.assertFalse(
            self.user_exists(chat_id)
        )

    def test_exception_rolls_back_changes(self) -> None:
        chat_id = 920000003
        unit_of_work = self.create_unit_of_work()

        with self.assertRaises(RuntimeError):
            with unit_of_work:
                unit_of_work.users.add(
                    User(
                        chat_id=chat_id,
                        username="failed_user",
                        role=Role.GUEST,
                    )
                )

                raise RuntimeError(
                    "Искусственная ошибка"
                )

        self.assertFalse(
            self.user_exists(chat_id)
        )

    def test_commit_and_rollback_outside_context_are_rejected(
        self,
    ) -> None:
        unit_of_work = self.create_unit_of_work()

        with self.assertRaises(RuntimeError):
            unit_of_work.commit()

        with self.assertRaises(RuntimeError):
            unit_of_work.rollback()


if __name__ == "__main__":
    unittest.main()