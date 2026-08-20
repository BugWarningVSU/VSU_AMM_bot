import os
import unittest
from datetime import timedelta

import psycopg

from src.adapters.output.postgres.unit_of_work import (
    PostgresUnitOfWork,
)
from src.application.use_cases.access_codes.generate_student_access_code import (
    GenerateStudentAccessCode,
)
from src.application.use_cases.access_codes.register_student_by_access_code import (
    RegisterStudentByAccessCode,
)
from src.domain.entities.user import User
from src.domain.exceptions import AccessCodeAlreadyUsedError
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup
from src.infrastructure.security.hmac_code_hasher import (
    HmacCodeHasher,
)
from src.infrastructure.security.secrets_access_code_generator import (
    SecretsAccessCodeGenerator,
)
from src.infrastructure.time.system_clock import SystemClock


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

ELDER_CHAT_ID = 930000001
STUDENT_CHAT_ID = 930000002
SECOND_STUDENT_CHAT_ID = 930000003

TEST_DIRECTION = "E2E-ПМИ"
TEST_GROUP_NUMBER = "99"

HMAC_SECRET = (
    "integration-test-secret-value-1234567890"
)


@unittest.skipUnless(
    TEST_DATABASE_URL,
    "TEST_DATABASE_URL is not configured",
)
class TestAccessCodeFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.cleanup_database()

        self.group = StudentGroup(
            course=1,
            direction=TEST_DIRECTION,
            groupNumber=TEST_GROUP_NUMBER,
        )
        self.hasher = HmacCodeHasher(
            HMAC_SECRET
        )
        self.clock = SystemClock()

        self.unit_of_work_factory = (
            lambda: PostgresUnitOfWork(
                connection_factory=(
                    lambda: psycopg.connect(
                        TEST_DATABASE_URL
                    )
                )
            )
        )

        # Создаём старосту, который будет генерировать код.
        with self.unit_of_work_factory() as unit_of_work:
            unit_of_work.users.add(
                User(
                    chat_id=ELDER_CHAT_ID,
                    username="e2e_elder",
                    role=Role.ELDER,
                    group=self.group,
                    subgroup=1,
                )
            )
            unit_of_work.commit()

    def tearDown(self) -> None:
        self.cleanup_database()

    def cleanup_database(self) -> None:
        if not TEST_DATABASE_URL:
            return

        with psycopg.connect(
            TEST_DATABASE_URL,
            autocommit=True,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM access_codes
                    WHERE created_by = %s
                       OR used_by IN (%s, %s)
                    """,
                    (
                        ELDER_CHAT_ID,
                        STUDENT_CHAT_ID,
                        SECOND_STUDENT_CHAT_ID,
                    ),
                )
                cursor.execute(
                    """
                    DELETE FROM users
                    WHERE chat_id IN (%s, %s, %s)
                    """,
                    (
                        ELDER_CHAT_ID,
                        STUDENT_CHAT_ID,
                        SECOND_STUDENT_CHAT_ID,
                    ),
                )
                cursor.execute(
                    """
                    DELETE FROM student_groups
                    WHERE course = %s
                      AND direction = %s
                      AND group_number = %s
                    """,
                    (
                        1,
                        TEST_DIRECTION,
                        TEST_GROUP_NUMBER,
                    ),
                )

    def test_generate_and_use_student_code(
        self,
    ) -> None:
        generate_code = GenerateStudentAccessCode(
            unit_of_work_factory=(
                self.unit_of_work_factory
            ),
            code_generator=(
                SecretsAccessCodeGenerator()
            ),
            code_hasher=self.hasher,
            clock=self.clock,
            code_lifetime=timedelta(hours=24),
        )

        register_student = (
            RegisterStudentByAccessCode(
                unit_of_work_factory=(
                    self.unit_of_work_factory
                ),
                code_hasher=self.hasher,
                clock=self.clock,
            )
        )

        raw_code = generate_code.execute(
            creator_chat_id=ELDER_CHAT_ID,
            group=self.group,
        )

        self.assertRegex(
            raw_code,
            r"^[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{4}-"
            r"[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{4}$",
        )

        student = register_student.execute(
            chat_id=STUDENT_CHAT_ID,
            username="e2e_student",
            raw_code=raw_code,
            subgroup=2,
        )

        self.assertEqual(
            student.chat_id,
            STUDENT_CHAT_ID,
        )
        self.assertIs(
            student.role,
            Role.STUDENT,
        )
        self.assertEqual(
            student.group,
            self.group,
        )
        self.assertEqual(
            student.subgroup,
            2,
        )

        code_hash = self.hasher.hash_code(
            raw_code
        )

        with self.unit_of_work_factory() as unit_of_work:
            stored_student = (
                unit_of_work.users.get_by_chat_id(
                    STUDENT_CHAT_ID
                )
            )
            stored_code = (
                unit_of_work.access_codes.get_by_hash(
                    code_hash
                )
            )

        self.assertIsNotNone(stored_student)
        self.assertIs(
            stored_student.role,
            Role.STUDENT,
        )
        self.assertEqual(
            stored_student.group,
            self.group,
        )

        self.assertIsNotNone(stored_code)
        self.assertEqual(
            stored_code.used_by,
            STUDENT_CHAT_ID,
        )
        self.assertIsNotNone(
            stored_code.used_at
        )

        # Второй студент не может применить тот же код.
        with self.assertRaises(
            AccessCodeAlreadyUsedError
        ):
            register_student.execute(
                chat_id=SECOND_STUDENT_CHAT_ID,
                username="second_student",
                raw_code=raw_code,
                subgroup=1,
            )

        with self.unit_of_work_factory() as unit_of_work:
            second_student = (
                unit_of_work.users.get_by_chat_id(
                    SECOND_STUDENT_CHAT_ID
                )
            )

        self.assertIsNone(second_student)


if __name__ == "__main__":
    unittest.main()