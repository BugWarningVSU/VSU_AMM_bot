"""Маппер для добавления студента"""

from collections.abc import Mapping
from typing import Any

from src.domain.value_objects.student_group import StudentGroup


class StudentGroupMapper:
    """Convert database values to and from StudentGroup."""

    @staticmethod
    def from_row(
        row: Mapping[str, Any],
        prefix: str = "",
    ) -> StudentGroup | None:
        """Create StudentGroup from a database row."""

        course = row[f"{prefix}course"]
        direction = row[f"{prefix}direction"]
        group_number = row[f"{prefix}group_number"]

        values = (
            course,
            direction,
            group_number,
        )

        if all(value is None for value in values):
            return None

        if any(value is None for value in values):
            raise ValueError(
                "Данные учебной группы заполнены не полностью"
            )

        return StudentGroup(
            course=int(course),
            direction=str(direction),
            groupNumber=str(group_number),
        )

    @staticmethod
    def to_values(
        group: StudentGroup,
    ) -> tuple[int, str, str]:
        """Return values used to save StudentGroup."""

        if not isinstance(group, StudentGroup):
            raise TypeError(
                "group должен быть экземпляром StudentGroup"
            )

        return (
            group.course,
            group.direction,
            group.groupNumber,
        )