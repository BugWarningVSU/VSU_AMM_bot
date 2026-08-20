from collections.abc import Callable

from src.application.exceptions import (
    AccessCodeNotFoundError,
    InvalidAccessCodeInputError,
    UserAlreadyRegisteredError,
)
from src.application.ports.security.code_hasher import CodeHasher
from src.application.ports.time.clock import Clock
from src.application.ports.unit_of_work import UnitOfWork
from src.domain.entities.user import User
from src.domain.value_objects.role import Role

class RegisterStudentByAccessCode:
    def __init__(self, unit_of_work_factory: Callable[[], UnitOfWork], code_hasher: CodeHasher,  clock: Clock) -> None:
        self.__unit_of_work_factory = unit_of_work_factory
        self.__code_hasher = code_hasher
        self.__clock = clock

    def execute(self, chat_id: int, username: str | None,raw_code: str,subgroup: int,) -> User:
        """Register a student and consume the access code."""

        normalized_code = self.__normalize_code(raw_code)
        code_hash = self.__code_hasher.hash_code(
            normalized_code
        )
        now = self.__clock.now()

        with self.__unit_of_work_factory() as unit_of_work:
            access_code_entity = (
                unit_of_work.access_codes.get_by_hash(
                    code_hash
                )
            )

            if access_code_entity is None:
                raise AccessCodeNotFoundError(
                    "Код регистрации не найден"
                )

            existing_user = (
                unit_of_work.users.get_by_chat_id(
                    chat_id
                )
            )

            if (
                existing_user is not None
                and existing_user.role is not Role.GUEST
            ):
                raise UserAlreadyRegisteredError(
                    "Пользователь уже зарегистрирован"
                )

            registered_user = User(
                chat_id=chat_id,
                username=username,
                role=Role.STUDENT,
                group=access_code_entity.group,
                subgroup=subgroup,
                newsletter_enabled=(
                    existing_user.newsletter_enabled
                    if existing_user is not None
                    else True
                ),
            )

            access_code_entity.mark_used(
                user_id=chat_id,
                now=now,
            )

            if existing_user is None:
                unit_of_work.users.add(
                    registered_user
                )
            else:
                existing_user.change_role(
                    new_role=Role.STUDENT,
                    group=access_code_entity.group,
                    subgroup=subgroup,
                )
                existing_user.change_username(
                    username
                )

                registered_user = existing_user

                unit_of_work.users.update(
                    registered_user
                )

            unit_of_work.access_codes.update(
                access_code_entity
            )
            unit_of_work.commit()

            return registered_user

    @staticmethod
    def __normalize_code(raw_code: str) -> str:
        """Validate and normalize a user-provided access code."""

        if not isinstance(raw_code, str):
            raise InvalidAccessCodeInputError(
                "Код регистрации должен быть строкой"
            )

        normalized_code = raw_code.strip()

        if not normalized_code:
            raise InvalidAccessCodeInputError(
                "Код регистрации не может быть пустым"
            )

        return normalized_code

            