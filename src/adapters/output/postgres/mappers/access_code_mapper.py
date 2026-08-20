"""Маппер для кода регичтрации в postgres"""

from collections.abc import Mapping
from typing import Any

from src.adapters.output.postgres.mappers.student_group_mapper import (
    StudentGroupMapper,
)
from src.domain.entities.access_code import AccessCode


class AccessCodeMapper:
    """Convert PostgreSQL rows and parameters for AccessCode."""

    @staticmethod
    def from_row(
        row: Mapping[str, Any],
    ) -> AccessCode:
        """Create AccessCode from a joined PostgreSQL row."""

        group = StudentGroupMapper.from_row(
            row,
            prefix="group_",
        )

        if group is None:
            raise ValueError(
                "Код доступа должен иметь учебную группу"
            )

        used_by = row["used_by"]

        return AccessCode(
            access_code_id=int(row["id"]),
            code_hash=str(row["code_hash"]),
            group=group,
            created_by=int(row["created_by"]),
            created_at=row["created_at"],
            expires_at=row["expires_at"],
            used_by=(
                None
                if used_by is None
                else int(used_by)
            ),
            used_at=row["used_at"],
        )

    @staticmethod
    def to_parameters(
        access_code: AccessCode,
        group_id: int,
    ) -> dict[str, object]:
        """Convert AccessCode into PostgreSQL query parameters."""

        if not isinstance(access_code, AccessCode):
            raise TypeError(
                "access_code должен быть экземпляром AccessCode"
            )

        if (
            not isinstance(group_id, int)
            or isinstance(group_id, bool)
            or group_id <= 0
        ):
            raise ValueError(
                "group_id должен быть положительным целым числом"
            )

        return {
            "id": access_code.id,
            "code_hash": access_code.code_hash,
            "group_id": group_id,
            "created_by": access_code.created_by,
            "created_at": access_code.created_at,
            "expires_at": access_code.expires_at,
            "used_by": access_code.used_by,
            "used_at": access_code.used_at,
        }