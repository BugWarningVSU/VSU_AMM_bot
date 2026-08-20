import unittest

from src.adapters.output.postgres.mappers.user_mapper import (
    UserMapper,
)
from src.domain.entities.user import User
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


class TestUserMapper(unittest.TestCase):
    def test_create_guest_from_row(self) -> None:
        row = {
            "chat_id": 100,
            "username": None,
            "role": "guest",
            "subgroup": None,
            "newsletter_enabled": True,
            "group_course": None,
            "group_direction": None,
            "group_group_number": None,
        }

        user = UserMapper.from_row(row)

        self.assertEqual(user.chat_id, 100)
        self.assertIsNone(user.username)
        self.assertIs(user.role, Role.GUEST)
        self.assertIsNone(user.group)
        self.assertIsNone(user.subgroup)
        self.assertTrue(user.newsletter_enabled)

    def test_create_student_from_row(self) -> None:
        row = {
            "chat_id": 200,
            "username": "student",
            "role": "student",
            "subgroup": 2,
            "newsletter_enabled": False,
            "group_course": 1,
            "group_direction": "ПМИ",
            "group_group_number": "1",
        }

        user = UserMapper.from_row(row)

        self.assertEqual(user.chat_id, 200)
        self.assertEqual(user.username, "student")
        self.assertIs(user.role, Role.STUDENT)
        self.assertEqual(
            user.group,
            StudentGroup(1, "ПМИ", "1"),
        )
        self.assertEqual(user.subgroup, 2)
        self.assertFalse(user.newsletter_enabled)

    def test_guest_is_converted_to_parameters(self) -> None:
        user = User(
            chat_id=100,
            username=None,
            role=Role.GUEST,
        )

        parameters = UserMapper.to_parameters(
            user,
            group_id=None,
        )

        self.assertEqual(
            parameters,
            {
                "chat_id": 100,
                "username": None,
                "role": "guest",
                "group_id": None,
                "subgroup": None,
                "newsletter_enabled": True,
            },
        )

    def test_student_is_converted_to_parameters(self) -> None:
        user = User(
            chat_id=200,
            username="student",
            role=Role.STUDENT,
            group=StudentGroup(1, "ПМИ", "1"),
            subgroup=3,
            newsletter_enabled=False,
        )

        parameters = UserMapper.to_parameters(
            user,
            group_id=5,
        )

        self.assertEqual(parameters["chat_id"], 200)
        self.assertEqual(parameters["role"], "student")
        self.assertEqual(parameters["group_id"], 5)
        self.assertEqual(parameters["subgroup"], 3)
        self.assertFalse(
            parameters["newsletter_enabled"]
        )

    def test_user_without_group_rejects_group_id(self) -> None:
        user = User(
            chat_id=100,
            username=None,
            role=Role.GUEST,
        )

        with self.assertRaises(ValueError):
            UserMapper.to_parameters(
                user,
                group_id=5,
            )

    def test_user_with_group_requires_group_id(self) -> None:
        user = User(
            chat_id=200,
            username=None,
            role=Role.STUDENT,
            group=StudentGroup(1, "ПМИ", "1"),
            subgroup=1,
        )

        invalid_values = (None, 0, -1, True, "5")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    UserMapper.to_parameters(
                        user,
                        group_id=value,
                    )

    def test_invalid_user_type_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            UserMapper.to_parameters(
                "not-a-user",
                group_id=None,
            )


if __name__ == "__main__":
    unittest.main()