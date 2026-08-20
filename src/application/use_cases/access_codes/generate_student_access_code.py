"""Use case for generating a student access code."""

from datetime import timedelta

from src.application.exceptions import (
    AccessCodeGenerationError,
    UserNotFoundError,
)
from collections.abc import Callable

from src.application.ports.unit_of_work import UnitOfWork
from src.application.ports.security.access_code_generator import (
    AccessCodeGenerator,
)
from src.application.ports.security.code_hasher import CodeHasher
from src.application.ports.time.clock import Clock
from src.domain.entities.access_code import AccessCode
from src.domain.policies.access_policy import AccessPolicy
from src.domain.value_objects.permission import Permission
from src.domain.value_objects.student_group import StudentGroup


class GenerateStudentAccessCode:
    """Generate and save a one-time student registration code."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        code_generator: AccessCodeGenerator,
        code_hasher: CodeHasher,
        clock: Clock,
        code_lifetime: timedelta,
        max_generation_attempts: int = 5,
        ) -> None:
        if not isinstance(code_lifetime, timedelta):
            raise TypeError("code_lifetime должен быть timedelta")

        if code_lifetime <= timedelta(0):
            raise ValueError("code_lifetime должен быть больше нуля")

        if (
            not isinstance(max_generation_attempts, int)
            or isinstance(max_generation_attempts, bool)
            or max_generation_attempts <= 0
        ):
            raise ValueError(
                "max_generation_attempts должен быть положительным целым числом"
            )

        self.__unit_of_work_factory = unit_of_work_factory
        self.__code_generator = code_generator
        self.__code_hasher = code_hasher
        self.__clock = clock
        self.__code_lifetime = code_lifetime
        self.__max_generation_attempts = max_generation_attempts
        self.__access_policy = AccessPolicy()

    def execute(
        self,
        creator_chat_id: int,
        group: StudentGroup | None = None,
        ) -> str:
        """Generate and save a student access code."""

        with self.__unit_of_work_factory() as unit_of_work:
            creator = unit_of_work.users.get_by_chat_id(
                creator_chat_id
            )

            if creator is None:
                raise UserNotFoundError(
                    f"Пользователь с chat_id={creator_chat_id} не найден"
                )

            self.__access_policy.require(
                creator,
                Permission.GENERATE_STUDENT_CODE,
            )

            target_group = (
                    group
                    if group is not None
                    else creator.group
                    )

            if target_group is None:
                raise AccessCodeGenerationError("Не указана группа для кода регистрации")

            created_at = self.__clock.now()
            expires_at = created_at + self.__code_lifetime

            for _ in range(self.__max_generation_attempts):
                raw_code = self.__code_generator.generate()

                if (
                    not isinstance(raw_code, str)
                    or not raw_code.strip()
                ):
                    raise AccessCodeGenerationError(
                        "Генератор вернул некорректный код"
                    )

                code_hash = self.__code_hasher.hash_code(
                    raw_code
                )

                if unit_of_work.access_codes.exists_by_hash(
                    code_hash
                ):
                    continue

                access_code = AccessCode(
                    code_hash=code_hash,
                    group=target_group,
                    created_by=creator.chat_id,
                    created_at=created_at,
                    expires_at=expires_at,
                )

                unit_of_work.access_codes.add(
                    access_code
                )
                unit_of_work.commit()

                return raw_code

            raise AccessCodeGenerationError(
                "Не удалось сгенерировать уникальный код"
            )