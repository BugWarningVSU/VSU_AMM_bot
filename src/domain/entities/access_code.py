"""One-time student access code domain entity."""

from datetime import datetime

from src.domain.exceptions import (
    AccessCodeAlreadyUsedError,
    AccessCodeExpiredError,
    InvalidAccessCodeError,
)
from src.domain.value_objects.student_group import StudentGroup


class AccessCode:
    """One-time code used to register a student."""

    def __init__(
        self,
        code_hash: str,
        group: StudentGroup,
        created_by: int,
        created_at: datetime,
        expires_at: datetime,
        access_code_id: int | None = None,
        used_by: int | None = None,
        used_at: datetime | None = None,
    ) -> None:
        self.__validate_optional_id(
            access_code_id,
            field_name="access_code_id",
        )

        if not isinstance(code_hash, str):
            raise InvalidAccessCodeError(
                "code_hash должен быть строкой"
            )

        if not code_hash:
            raise InvalidAccessCodeError(
                "code_hash не может быть пустым"
            )

        if code_hash != code_hash.strip():
            raise InvalidAccessCodeError(
                "code_hash не должен содержать внешние пробелы"
            )

        if not isinstance(group, StudentGroup):
            raise InvalidAccessCodeError(
                "group должен быть экземпляром StudentGroup"
            )

        self.__validate_positive_id(
            created_by,
            field_name="created_by",
        )

        self.__validate_datetime(
            created_at,
            field_name="created_at",
        )
        self.__validate_datetime(
            expires_at,
            field_name="expires_at",
        )
        self.__validate_period(
            created_at=created_at,
            expires_at=expires_at,
        )
        self.__validate_usage_state(
            used_by=used_by,
            used_at=used_at,
            created_at=created_at,
            expires_at=expires_at,
        )

        self.__id = access_code_id
        self.__code_hash = code_hash
        self.__group = group
        self.__created_by = created_by
        self.__created_at = created_at
        self.__expires_at = expires_at
        self.__used_by = used_by
        self.__used_at = used_at

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def code_hash(self) -> str:
        return self.__code_hash

    @property
    def group(self) -> StudentGroup:
        return self.__group

    @property
    def created_by(self) -> int:
        return self.__created_by

    @property
    def created_at(self) -> datetime:
        return self.__created_at

    @property
    def expires_at(self) -> datetime:
        return self.__expires_at

    @property
    def used_by(self) -> int | None:
        return self.__used_by

    @property
    def used_at(self) -> datetime | None:
        return self.__used_at

    def is_available(self, now: datetime) -> bool:
        """Return whether the code can be used at the given time."""

        self.__validate_datetime(
            now,
            field_name="now",
        )

        return (
            self.__used_by is None
            and self.__used_at is None
            and self.__created_at <= now < self.__expires_at
        )

    def mark_used(
        self,
        user_id: int,
        now: datetime,
    ) -> None:
        """Mark the code as used by a particular user."""

        self.__validate_positive_id(
            user_id,
            field_name="user_id",
        )
        self.__validate_datetime(
            now,
            field_name="now",
        )

        if (
            self.__used_by is not None
            or self.__used_at is not None
        ):
            raise AccessCodeAlreadyUsedError(
                "Код уже был использован"
            )

        if now < self.__created_at:
            raise InvalidAccessCodeError(
                "Код нельзя использовать до его создания"
            )

        if now >= self.__expires_at:
            raise AccessCodeExpiredError(
                "Срок действия кода истёк"
            )

        self.__used_by = user_id
        self.__used_at = now

    @staticmethod
    def __validate_optional_id(
        value: int | None,
        field_name: str,
    ) -> None:
        """Validate an optional positive identifier."""

        if value is None:
            return

        AccessCode.__validate_positive_id(
            value,
            field_name=field_name,
        )

    @staticmethod
    def __validate_positive_id(
        value: int,
        field_name: str,
    ) -> None:
        """Validate a required positive identifier."""

        if (
            not isinstance(value, int)
            or isinstance(value, bool)
            or value <= 0
        ):
            raise InvalidAccessCodeError(
                f"{field_name} должен быть "
                "положительным целым числом"
            )

    @staticmethod
    def __validate_datetime(
        value: datetime,
        field_name: str,
    ) -> None:
        """Validate a timezone-aware datetime."""

        if not isinstance(value, datetime):
            raise InvalidAccessCodeError(
                f"{field_name} должен быть datetime"
            )

        if (
            value.tzinfo is None
            or value.utcoffset() is None
        ):
            raise InvalidAccessCodeError(
                f"{field_name} должен содержать часовой пояс"
            )

    @staticmethod
    def __validate_period(
        created_at: datetime,
        expires_at: datetime,
    ) -> None:
        """Validate the access-code lifetime."""

        if expires_at <= created_at:
            raise InvalidAccessCodeError(
                "expires_at должен быть позже created_at"
            )

    @classmethod
    def __validate_usage_state(
        cls,
        used_by: int | None,
        used_at: datetime | None,
        created_at: datetime,
        expires_at: datetime,
    ) -> None:
        """Validate restored usage state."""

        has_used_by = used_by is not None
        has_used_at = used_at is not None

        if has_used_by != has_used_at:
            raise InvalidAccessCodeError(
                "used_by и used_at должны быть "
                "заполнены одновременно"
            )

        if used_by is None or used_at is None:
            return

        cls.__validate_positive_id(
            used_by,
            field_name="used_by",
        )
        cls.__validate_datetime(
            used_at,
            field_name="used_at",
        )

        if used_at < created_at:
            raise InvalidAccessCodeError(
                "used_at не может быть раньше created_at"
            )

        if used_at >= expires_at:
            raise InvalidAccessCodeError(
                "used_at должен быть раньше expires_at"
            )