"""Маппер для postgres и user"""

from collections.abc import Mapping
from typing import Any

from src.adapters.output.postgres.mappers.student_group_mapper import (
    StudentGroupMapper,
)
from src.domain.entities.user import User
from src.domain.value_objects.role import Role


class UserMapper:
    """Convert PostgreSQL rows and parameters for User."""

    @staticmethod
    def from_row(
        row: Mapping[str, Any],
    ) -> User:
        """Create a User entity from a joined PostgreSQL row."""

        group = StudentGroupMapper.from_row(
            row,
            prefix="group_",
        )

        username = row["username"]
        subgroup = row["subgroup"]

        return User(
            chat_id=int(row["chat_id"]),
            username=(
                None
                if username is None
                else str(username)
            ),
            role=Role(str(row["role"])),
            group=group,
            subgroup=(
                None
                if subgroup is None
                else int(subgroup)
            ),
            newsletter_enabled=row[
                "newsletter_enabled"
            ],
        )

    @staticmethod
    def to_parameters(
        user: User,
        group_id: int | None,
    ) -> dict[str, object]:
        """Convert User into PostgreSQL query parameters."""

        if not isinstance(user, User):
            raise TypeError(
                "user должен быть экземпляром User"
            )

        if user.group is None:
            if group_id is not None:
                raise ValueError(
                    "Пользователь без группы не может иметь group_id"
                )
        else:
            if (
                not isinstance(group_id, int)
                or isinstance(group_id, bool)
                or group_id <= 0
            ):
                raise ValueError(
                    "Пользователь с группой должен иметь "
                    "положительный group_id"
                )

        return {
            "chat_id": user.chat_id,
            "username": user.username,
            "role": user.role.value,
            "group_id": group_id,
            "subgroup": user.subgroup,
            "newsletter_enabled": (
                user.newsletter_enabled
            ),
        }