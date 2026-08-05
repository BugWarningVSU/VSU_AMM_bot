"""Tests for StudentGroup."""

import unittest

from src.domain.exceptions import InvalidStudentGroupError
from src.domain.value_objects.student_group import StudentGroup


class StudentGroupTestCase(unittest.TestCase):
    def test_create_valid_group(self) -> None:
        group = StudentGroup(
            course=1,
            direction="ПМИ",
            groupNumber="1",
        )

        self.assertEqual(group.course, 1)
        self.assertEqual(group.direction, "ПМИ")
        self.assertEqual(group.groupNumber, "1")

    def test_remove_surrounding_spaces(self) -> None:
        group = StudentGroup(
            course=2,
            direction=" ПМИ ",
            groupNumber=" 2 ",
        )

        self.assertEqual(group.direction, "ПМИ")
        self.assertEqual(group.groupNumber, "2")

    def test_equal_groups_have_equal_hashes(self) -> None:
        first = StudentGroup(1, "ПМИ", "1")
        second = StudentGroup(1, "ПМИ", "1")

        self.assertEqual(first, second)
        self.assertEqual(hash(first), hash(second))

    def test_different_groups_are_not_equal(self) -> None:
        first = StudentGroup(1, "ПМИ", "1")
        second = StudentGroup(1, "ПМИ", "2")

        self.assertNotEqual(first, second)

    def test_reject_course_below_range(self) -> None:
        with self.assertRaises(InvalidStudentGroupError):
            StudentGroup(0, "ПМИ", "1")

    def test_reject_course_above_range(self) -> None:
        with self.assertRaises(InvalidStudentGroupError):
            StudentGroup(7, "ПМИ", "1")

    def test_reject_empty_direction(self) -> None:
        with self.assertRaises(InvalidStudentGroupError):
            StudentGroup(1, "   ", "1")

    def test_reject_empty_group_number(self) -> None:
        with self.assertRaises(InvalidStudentGroupError):
            StudentGroup(1, "ПМИ", "   ")


if __name__ == "__main__":
    unittest.main()