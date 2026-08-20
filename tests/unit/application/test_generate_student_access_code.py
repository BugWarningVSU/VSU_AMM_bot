import unittest
from datetime import datetime, timedelta, timezone

from src.application.exceptions import (
    AccessCodeGenerationError,
    UserNotFoundError,
)
from src.application.ports.repositories.access_code_repository import (
    AccessCodeRepository,
)
from src.application.ports.repositories.user_repository import UserRepository
from src.application.ports.security.access_code_generator import (
    AccessCodeGenerator,
)
from src.application.ports.security.code_hasher import CodeHasher
from src.application.ports.time.clock import Clock
from src.application.ports.unit_of_work import UnitOfWork
from src.application.use_cases.access_codes.generate_student_access_code import (
    GenerateStudentAccessCode,
)
from src.domain.entities.access_code import AccessCode
from src.domain.entities.user import User
from src.domain.exceptions import AccessDeniedError
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


class FakeUserRepository(UserRepository):
    def __init__(
        self,
        users: list[User] | None = None,
    ) -> None:
        self.users = {
            user.chat_id: user
            for user in (users or [])
        }

    def get_by_chat_id(
        self,
        chat_id: int,
    ) -> User | None:
        return self.users.get(chat_id)

    def add(self, user: User) -> None:
        self.users[user.chat_id] = user

    def update(self, user: User) -> None:
        self.users[user.chat_id] = user


class FakeAccessCodeRepository(AccessCodeRepository):
    def __init__(self) -> None:
        self.access_codes: list[AccessCode] = []
        self.existing_hashes: set[str] = set()

    def add(
        self,
        access_code: AccessCode,
    ) -> None:
        self.access_codes.append(access_code)
        self.existing_hashes.add(
            access_code.code_hash
        )

    def get_by_hash(
        self,
        code_hash: str,
    ) -> AccessCode | None:
        for access_code in self.access_codes:
            if access_code.code_hash == code_hash:
                return access_code

        return None

    def update(
        self,
        access_code: AccessCode,
    ) -> None:
        return None

    def exists_by_hash(
        self,
        code_hash: str,
    ) -> bool:
        return code_hash in self.existing_hashes


class FakeUnitOfWork(UnitOfWork):
    def __init__(
        self,
        users: FakeUserRepository,
        access_codes: FakeAccessCodeRepository,
    ) -> None:
        self.__users = users
        self.__access_codes = access_codes
        self.committed = False
        self.rolled_back = False

    @property
    def users(self) -> FakeUserRepository:
        return self.__users

    @property
    def access_codes(
        self,
    ) -> FakeAccessCodeRepository:
        return self.__access_codes

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True


class FixedClock(Clock):
    def __init__(
        self,
        current_time: datetime,
    ) -> None:
        self.current_time = current_time

    def now(self) -> datetime:
        return self.current_time


class FakeCodeGenerator(AccessCodeGenerator):
    def __init__(
        self,
        codes: list[str],
    ) -> None:
        self.codes = codes
        self.call_count = 0

    def generate(self) -> str:
        code = self.codes[self.call_count]
        self.call_count += 1

        return code


class FakeCodeHasher(CodeHasher):
    def hash_code(
        self,
        raw_code: str,
    ) -> str:
        return f"hash:{raw_code}"

    def verify(
        self,
        raw_code: str,
        code_hash: str,
    ) -> bool:
        return self.hash_code(raw_code) == code_hash


class TestGenerateStudentAccessCode(unittest.TestCase):
    def setUp(self) -> None:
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

        self.elder = User(
            100,
            "elder_username",
            Role.ELDER,
            self.group,
            1,
        )

        self.user_repository = FakeUserRepository(
            [self.elder]
        )
        self.access_code_repository = (
            FakeAccessCodeRepository()
        )

        self.unit_of_work = FakeUnitOfWork(
            users=self.user_repository,
            access_codes=self.access_code_repository,
        )

        self.clock = FixedClock(self.now)
        self.hasher = FakeCodeHasher()

    def create_use_case(
        self,
        generated_codes: list[str] | None = None,
        max_attempts: int = 5,
    ) -> GenerateStudentAccessCode:
        generator = FakeCodeGenerator(
            generated_codes or ["ABCD-1234"]
        )

        return GenerateStudentAccessCode(
            unit_of_work_factory=lambda: self.unit_of_work,
            code_generator=generator,
            code_hasher=self.hasher,
            clock=self.clock,
            code_lifetime=timedelta(hours=24),
            max_generation_attempts=max_attempts,
        )

    def test_elder_can_generate_access_code(self) -> None:
        use_case = self.create_use_case()

        raw_code = use_case.execute(
            creator_chat_id=self.elder.chat_id,
            group=self.group,
        )

        self.assertEqual(raw_code, "ABCD-1234")
        self.assertEqual(
            len(self.access_code_repository.access_codes),
            1,
        )

        saved_code = (
            self.access_code_repository.access_codes[0]
        )

        self.assertEqual(
            saved_code.code_hash,
            "hash:ABCD-1234",
        )
        self.assertEqual(
            saved_code.group,
            self.group,
        )
        self.assertEqual(
            saved_code.created_by,
            self.elder.chat_id,
        )
        self.assertEqual(
            saved_code.created_at,
            self.now,
        )
        self.assertEqual(
            saved_code.expires_at,
            self.now + timedelta(hours=24),
        )
        self.assertTrue(
            self.unit_of_work.committed
        )

    def test_unknown_user_cannot_generate_code(
        self,
    ) -> None:
        use_case = self.create_use_case()

        with self.assertRaises(UserNotFoundError):
            use_case.execute(
                creator_chat_id=999,
                group=self.group,
            )

        self.assertEqual(
            len(self.access_code_repository.access_codes),
            0,
        )
        self.assertFalse(
            self.unit_of_work.committed
        )

    def test_guest_cannot_generate_code(self) -> None:
        guest = User(
            200,
            "guest_username",
            Role.GUEST,
        )
        self.user_repository.add(guest)

        use_case = self.create_use_case()

        with self.assertRaises(AccessDeniedError):
            use_case.execute(
                creator_chat_id=guest.chat_id,
                group=self.group,
            )

        self.assertEqual(
            len(self.access_code_repository.access_codes),
            0,
        )
        self.assertFalse(
            self.unit_of_work.committed
        )

    def test_collision_causes_another_code_to_be_generated(
        self,
    ) -> None:
        self.access_code_repository.existing_hashes.add(
            "hash:OLD-CODE"
        )

        use_case = self.create_use_case(
            generated_codes=[
                "OLD-CODE",
                "NEW-CODE",
            ]
        )

        raw_code = use_case.execute(
            creator_chat_id=self.elder.chat_id,
            group=self.group,
        )

        self.assertEqual(raw_code, "NEW-CODE")
        self.assertEqual(
            self.access_code_repository
            .access_codes[0]
            .code_hash,
            "hash:NEW-CODE",
        )
        self.assertTrue(
            self.unit_of_work.committed
        )

    def test_generation_fails_after_maximum_attempts(
        self,
    ) -> None:
        self.access_code_repository.existing_hashes.update(
            {
                "hash:CODE-1",
                "hash:CODE-2",
            }
        )

        use_case = self.create_use_case(
            generated_codes=[
                "CODE-1",
                "CODE-2",
            ],
            max_attempts=2,
        )

        with self.assertRaises(
            AccessCodeGenerationError
        ):
            use_case.execute(
                creator_chat_id=self.elder.chat_id,
                group=self.group,
            )

        self.assertEqual(
            len(self.access_code_repository.access_codes),
            0,
        )
        self.assertFalse(
            self.unit_of_work.committed
        )

    def test_generator_cannot_return_empty_code(
        self,
    ) -> None:
        use_case = self.create_use_case(
            generated_codes=["   "]
        )

        with self.assertRaises(
            AccessCodeGenerationError
        ):
            use_case.execute(
                creator_chat_id=self.elder.chat_id,
                group=self.group,
            )

        self.assertEqual(
            len(self.access_code_repository.access_codes),
            0,
        )
        self.assertFalse(
            self.unit_of_work.committed
        )

    def test_code_lifetime_must_be_positive(
        self,
    ) -> None:
        with self.assertRaises(ValueError):
            GenerateStudentAccessCode(
                unit_of_work_factory=(
                    lambda: self.unit_of_work
                ),
                code_generator=FakeCodeGenerator(
                    ["CODE"]
                ),
                code_hasher=self.hasher,
                clock=self.clock,
                code_lifetime=timedelta(0),
            )

    def test_maximum_attempts_must_be_positive_integer(
        self,
    ) -> None:
        invalid_values = (0, -1, True)

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    GenerateStudentAccessCode(
                        unit_of_work_factory=(
                            lambda: self.unit_of_work
                        ),
                        code_generator=(
                            FakeCodeGenerator(["CODE"])
                        ),
                        code_hasher=self.hasher,
                        clock=self.clock,
                        code_lifetime=timedelta(
                            hours=24
                        ),
                        max_generation_attempts=value,
                    )

    def test_elder_group_is_used_when_group_not_provided(
        self,
    ) -> None:
        use_case = self.create_use_case()

        raw_code = use_case.execute(
            creator_chat_id=self.elder.chat_id,
        )

        self.assertEqual(raw_code, "ABCD-1234")

        saved_code = (
            self.access_code_repository.access_codes[0]
        )

        self.assertEqual(
            saved_code.group,
            self.elder.group,
        )
        self.assertTrue(
            self.unit_of_work.committed
        )
if __name__ == "__main__":
    unittest.main()