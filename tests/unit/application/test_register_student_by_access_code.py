import unittest
from datetime import datetime, timedelta, timezone

from src.application.exceptions import (
    AccessCodeNotFoundError,
    InvalidAccessCodeInputError,
    UserAlreadyRegisteredError,
)
from src.application.ports.repositories.access_code_repository import (
    AccessCodeRepository,
)
from src.application.ports.repositories.user_repository import UserRepository
from src.application.ports.security.code_hasher import CodeHasher
from src.application.ports.time.clock import Clock
from src.application.ports.unit_of_work import UnitOfWork
from src.application.use_cases.access_codes.register_student_by_access_code import (
    RegisterStudentByAccessCode,
)
from src.domain.entities.access_code import AccessCode
from src.domain.entities.user import User
from src.domain.exceptions import (
    AccessCodeAlreadyUsedError,
    AccessCodeExpiredError,
    InvalidSubgroupError,
)
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


class FakeUserRepository(UserRepository):
    def __init__(self) -> None:
        self.users: dict[int, User] = {}
        self.added_users: list[User] = []
        self.updated_users: list[User] = []

    def get_by_chat_id(self, chat_id: int) -> User | None:
        return self.users.get(chat_id)

    def add(self, user: User) -> None:
        self.users[user.chat_id] = user
        self.added_users.append(user)

    def update(self, user: User) -> None:
        self.users[user.chat_id] = user
        self.updated_users.append(user)


class FakeAccessCodeRepository(AccessCodeRepository):
    def __init__(self) -> None:
        self.access_codes: dict[str, AccessCode] = {}
        self.updated_codes: list[AccessCode] = []

    def add(self, access_code: AccessCode) -> None:
        self.access_codes[access_code.code_hash] = access_code

    def get_by_hash(self, code_hash: str) -> AccessCode | None:
        return self.access_codes.get(code_hash)

    def update(self, access_code: AccessCode) -> None:
        self.access_codes[access_code.code_hash] = access_code
        self.updated_codes.append(access_code)

    def exists_by_hash(self, code_hash: str) -> bool:
        return code_hash in self.access_codes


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
    def access_codes(self) -> FakeAccessCodeRepository:
        return self.__access_codes

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True


class FakeCodeHasher(CodeHasher):
    def hash_code(self, raw_code: str) -> str:
        return f"hash:{raw_code}"

    def verify(
        self,
        raw_code: str,
        code_hash: str,
    ) -> bool:
        return self.hash_code(raw_code) == code_hash


class FixedClock(Clock):
    def __init__(self, current_time: datetime) -> None:
        self.current_time = current_time

    def now(self) -> datetime:
        return self.current_time


class TestRegisterStudentByAccessCode(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime(
            2026,
            8,
            11,
            12,
            0,
            tzinfo=timezone.utc,
        )
        self.group = StudentGroup(1, "ПМИ", "1")

        self.user_repository = FakeUserRepository()
        self.access_code_repository = FakeAccessCodeRepository()

        self.unit_of_work = FakeUnitOfWork(
            users=self.user_repository,
            access_codes=self.access_code_repository,
        )

        self.use_case = RegisterStudentByAccessCode(
            unit_of_work_factory=lambda: self.unit_of_work,
            code_hasher=FakeCodeHasher(),
            clock=FixedClock(self.now),
        )

    def add_valid_access_code(
        self,
        raw_code: str = "VALID-CODE",
    ) -> AccessCode:
        access_code = AccessCode(
            code_hash=f"hash:{raw_code}",
            group=self.group,
            created_by=100,
            created_at=self.now - timedelta(hours=1),
            expires_at=self.now + timedelta(hours=1),
        )
        self.access_code_repository.add(access_code)

        return access_code

    def test_register_new_student(self) -> None:
        access_code = self.add_valid_access_code()

        user = self.use_case.execute(
            chat_id=200,
            username="student_name",
            raw_code="VALID-CODE",
            subgroup=2,
        )

        self.assertEqual(user.chat_id, 200)
        self.assertEqual(user.username, "student_name")
        self.assertIs(user.role, Role.STUDENT)
        self.assertEqual(user.group, self.group)
        self.assertEqual(user.subgroup, 2)

        self.assertEqual(access_code.used_by, 200)
        self.assertEqual(access_code.used_at, self.now)

        self.assertEqual(
            self.user_repository.added_users,
            [user],
        )
        self.assertEqual(
            self.access_code_repository.updated_codes,
            [access_code],
        )
        self.assertTrue(self.unit_of_work.committed)

    def test_register_existing_guest(self) -> None:
        guest = User(
            chat_id=200,
            username="old_name",
            role=Role.GUEST,
        )
        guest.disable_newsletter()
        self.user_repository.add(guest)
        self.user_repository.added_users.clear()

        self.add_valid_access_code()

        user = self.use_case.execute(
            chat_id=200,
            username="new_name",
            raw_code="VALID-CODE",
            subgroup=3,
        )

        self.assertIs(user, guest)
        self.assertEqual(user.username, "new_name")
        self.assertIs(user.role, Role.STUDENT)
        self.assertEqual(user.group, self.group)
        self.assertEqual(user.subgroup, 3)
        self.assertFalse(user.newsletter_enabled)

        self.assertEqual(
            self.user_repository.updated_users,
            [guest],
        )
        self.assertEqual(
            self.user_repository.added_users,
            [],
        )
        self.assertTrue(self.unit_of_work.committed)

    def test_code_is_normalized_before_hashing(self) -> None:
        self.add_valid_access_code()

        user = self.use_case.execute(
            chat_id=200,
            username=None,
            raw_code="   VALID-CODE   ",
            subgroup=1,
        )

        self.assertIs(user.role, Role.STUDENT)
        self.assertTrue(self.unit_of_work.committed)

    def test_unknown_code_is_rejected(self) -> None:
        with self.assertRaises(AccessCodeNotFoundError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code="UNKNOWN",
                subgroup=1,
            )

        self.assertFalse(self.unit_of_work.committed)

    def test_empty_code_is_rejected(self) -> None:
        with self.assertRaises(InvalidAccessCodeInputError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code="   ",
                subgroup=1,
            )

        self.assertFalse(self.unit_of_work.committed)

    def test_non_string_code_is_rejected(self) -> None:
        with self.assertRaises(InvalidAccessCodeInputError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code=123,
                subgroup=1,
            )

        self.assertFalse(self.unit_of_work.committed)

    def test_registered_user_cannot_register_again(self) -> None:
        student = User(
            chat_id=200,
            username="student",
            role=Role.STUDENT,
            group=self.group,
            subgroup=1,
        )
        self.user_repository.add(student)

        access_code = self.add_valid_access_code()

        with self.assertRaises(UserAlreadyRegisteredError):
            self.use_case.execute(
                chat_id=200,
                username="student",
                raw_code="VALID-CODE",
                subgroup=2,
            )

        self.assertIsNone(access_code.used_by)
        self.assertIsNone(access_code.used_at)
        self.assertFalse(self.unit_of_work.committed)

    def test_expired_code_is_rejected(self) -> None:
        access_code = AccessCode(
            code_hash="hash:EXPIRED",
            group=self.group,
            created_by=100,
            created_at=self.now - timedelta(hours=2),
            expires_at=self.now - timedelta(hours=1),
        )
        self.access_code_repository.add(access_code)

        with self.assertRaises(AccessCodeExpiredError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code="EXPIRED",
                subgroup=1,
            )

        self.assertEqual(
            self.user_repository.added_users,
            [],
        )
        self.assertFalse(self.unit_of_work.committed)

    def test_used_code_is_rejected(self) -> None:
        access_code = self.add_valid_access_code()
        access_code.mark_used(
            user_id=300,
            now=self.now - timedelta(minutes=10),
        )

        with self.assertRaises(AccessCodeAlreadyUsedError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code="VALID-CODE",
                subgroup=1,
            )

        self.assertEqual(access_code.used_by, 300)
        self.assertFalse(self.unit_of_work.committed)

    def test_invalid_subgroup_does_not_consume_code(self) -> None:
        access_code = self.add_valid_access_code()

        with self.assertRaises(InvalidSubgroupError):
            self.use_case.execute(
                chat_id=200,
                username=None,
                raw_code="VALID-CODE",
                subgroup=11,
            )

        self.assertIsNone(access_code.used_by)
        self.assertIsNone(access_code.used_at)
        self.assertFalse(self.unit_of_work.committed)


if __name__ == "__main__":
    unittest.main()