"""Tests for User entity."""

import unittest

#from VSU_AMM_bot.src.domain.entities import user
from src.domain.entities.user import User
from src.domain.exceptions import (
    InvalidSubgroupError,
    InvalidUserStateError,
)
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


class UserTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.group = StudentGroup(1, "ПМИ", "1")

    def test_create_guest(self) -> None:
        user = User(
            chat_id=100,
            username="guest",
            role=Role.GUEST,
        )

        self.assertEqual(user.chat_id, 100)
        self.assertEqual(user.username, "guest")
        self.assertEqual(user.role, Role.GUEST)
        self.assertIsNone(user.group)
        self.assertIsNone(user.subgroup)
        self.assertTrue(user.newsletter_enabled)

    def test_create_admin(self) -> None:
        user = User(
            chat_id=116,
            username="admin",
            role=Role.ADMIN,
        )

        self.assertEqual(user.chat_id, 116)
        self.assertEqual(user.username, "admin")
        self.assertEqual(user.role, Role.ADMIN)
        self.assertIsNone(user.group)
        self.assertIsNone(user.subgroup)
        self.assertTrue(user.newsletter_enabled)

    def test_create_editor(self) -> None:
        user = User(
            chat_id=117,
            username="editor",
            role=Role.EDITOR,
        )

        self.assertEqual(user.chat_id, 117)
        self.assertEqual(user.username, "editor")
        self.assertEqual(user.role, Role.EDITOR)
        self.assertIsNone(user.group)
        self.assertIsNone(user.subgroup)
        self.assertTrue(user.newsletter_enabled)

    def test_create_student(self) -> None:
        user = User(
            chat_id=101,
            username="student",
            role=Role.STUDENT,
            group=self.group,
            subgroup=1,
        )

        self.assertEqual(user.role, Role.STUDENT)
        self.assertEqual(user.group, self.group)
        self.assertEqual(user.subgroup, 1)

    def test_create_elder(self) -> None:
        user = User(
            chat_id=102,
            username="elder",
            role=Role.ELDER,
            group=self.group,
            subgroup=10,
        )

        self.assertEqual(user.role, Role.ELDER)
        self.assertEqual(user.group, self.group)
        self.assertEqual(user.subgroup, 10)

    def test_allow_missing_username(self) -> None:
        user = User(
            chat_id=103,
            username=None,
            role=Role.GUEST,
        )

        self.assertIsNone(user.username)

    def test_allow_student_without_username(self) -> None:
        user = User(
            chat_id=104,
            username=None,
            role=Role.STUDENT,
            group=self.group,
            subgroup=1,
        )

        self.assertIsNone(user.username)

    def test_normalize_username(self) -> None:
        user = User(
            chat_id=105,
            username="  ivan  ",
            role=Role.GUEST,
        )

        self.assertEqual(user.username, "ivan")

    def test_empty_username_becomes_none(self) -> None:
        user = User(
            chat_id=106,
            username="   ",
            role=Role.GUEST,
        )

        self.assertIsNone(user.username)

    def test_reject_non_positive_chat_id(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=0,
                username=None,
                role=Role.GUEST,
            )

    def test_reject_invalid_role(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=107,
                username=None,
                role="guest",  # type: ignore[arg-type]
            )

    def test_student_requires_group(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=108,
                username=None,
                role=Role.STUDENT,
                subgroup=1,
            )

    def test_student_requires_subgroup(self) -> None:
        with self.assertRaises(InvalidSubgroupError):
            User(
                chat_id=109,
                username=None,
                role=Role.STUDENT,
                group=self.group,
            )

    def test_reject_subgroup_below_range(self) -> None:
        with self.assertRaises(InvalidSubgroupError):
            User(
                chat_id=110,
                username=None,
                role=Role.STUDENT,
                group=self.group,
                subgroup=0,
            )

    def test_reject_subgroup_above_range(self) -> None:
        with self.assertRaises(InvalidSubgroupError):
            User(
                chat_id=111,
                username=None,
                role=Role.STUDENT,
                group=self.group,
                subgroup=11,
            )

    def test_guest_cannot_have_subgroup(self) -> None:
        with self.assertRaises(InvalidSubgroupError):
            User(
                chat_id=112,
                username=None,
                role=Role.GUEST,
                subgroup=1,
            )

    def test_reject_invalid_group_type(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=113,
                username=None,
                role=Role.STUDENT,
                group="ПМИ-1",  # type: ignore[arg-type]
                subgroup=1,
            )

    def test_reject_invalid_username_type(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=114,
                username=123,  # type: ignore[arg-type]
                role=Role.GUEST,
            )

    def test_reject_invalid_newsletter_value(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            User(
                chat_id=115,
                username=None,
                role=Role.GUEST,
                newsletter_enabled="yes",  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main()