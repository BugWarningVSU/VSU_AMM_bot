import unittest

from src.adapters.output.postgres.mappers.student_group_mapper import (
    StudentGroupMapper,
)
from src.domain.value_objects.student_group import StudentGroup


class TestStudentGroupMapper(unittest.TestCase):
    def test_create_group_from_row(self) -> None:
        row = {
            "course": 1,
            "direction": "ПМИ",
            "group_number": "1",
        }

        group = StudentGroupMapper.from_row(row)

        self.assertEqual(
            group,
            StudentGroup(1, "ПМИ", "1"),
        )

    def test_create_group_from_prefixed_row(self) -> None:
        row = {
            "group_course": 2,
            "group_direction": "ФИИТ",
            "group_group_number": "3",
        }

        group = StudentGroupMapper.from_row(
            row,
            prefix="group_",
        )

        self.assertEqual(
            group,
            StudentGroup(2, "ФИИТ", "3"),
        )

    def test_all_null_group_values_return_none(self) -> None:
        row = {
            "group_course": None,
            "group_direction": None,
            "group_group_number": None,
        }

        group = StudentGroupMapper.from_row(
            row,
            prefix="group_",
        )

        self.assertIsNone(group)

    def test_partially_filled_group_is_rejected(self) -> None:
        row = {
            "group_course": 1,
            "group_direction": "ПМИ",
            "group_group_number": None,
        }

        with self.assertRaises(ValueError):
            StudentGroupMapper.from_row(
                row,
                prefix="group_",
            )

    def test_group_is_converted_to_database_values(self) -> None:
        group = StudentGroup(1, "ПМИ", "1")

        values = StudentGroupMapper.to_values(group)

        self.assertEqual(
            values,
            (1, "ПМИ", "1"),
        )

    def test_invalid_group_type_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            StudentGroupMapper.to_values("ПМИ-1")


if __name__ == "__main__":
    unittest.main()