"""Tests for role-based access policy."""

import unittest

from src.domain.entities.user import User
from src.domain.exceptions import (
    AccessDeniedError,
    InvalidUserStateError,
)
from src.domain.policies.access_policy import AccessPolicy
from src.domain.value_objects.permission import Permission
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup


class AccessPolicyTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = AccessPolicy()
        self.group = StudentGroup(1, "ПМИ", "1")

        self.guest = User(
            chat_id=200,
            username=None,
            role=Role.GUEST,
        )

        self.student = User(
            chat_id=201,
            username=None,
            role=Role.STUDENT,
            group=self.group,
            subgroup=1,
        )

        self.elder = User(
            chat_id=202,
            username=None,
            role=Role.ELDER,
            group=self.group,
            subgroup=1,
        )

        self.editor = User(
            chat_id=203,
            username=None,
            role=Role.EDITOR,
        )

        self.admin = User(
            chat_id=204,
            username=None,
            role=Role.ADMIN,
        )

    def test_guest_has_no_permissions(self) -> None:
        permissions = self.policy.permissions_for(Role.GUEST)

        self.assertEqual(permissions, frozenset())

    def test_student_has_expected_permissions(self) -> None:
        permissions = self.policy.permissions_for(Role.STUDENT)

        self.assertEqual(
            permissions,
            frozenset(
                {
                    Permission.VIEW_SCHEDULE,
                    Permission.VIEW_FILES,
                    Permission.JOIN_QUEUE,
                }
            ),
        )

    def test_elder_has_group_management_permissions(self) -> None:
        permissions = self.policy.permissions_for(Role.ELDER)

        self.assertIn(
            Permission.GENERATE_STUDENT_CODE,
            permissions,
        )
        self.assertIn(
            Permission.MANAGE_GROUP,
            permissions,
        )
        self.assertIn(
            Permission.SEND_GROUP_MAILING,
            permissions,
        )
        self.assertNotIn(
            Permission.MANAGE_USERS,
            permissions,
        )

    def test_editor_and_admin_have_all_permissions(self) -> None:
        all_permissions = frozenset(Permission)

        self.assertEqual(
            self.policy.permissions_for(Role.EDITOR),
            all_permissions,
        )
        self.assertEqual(
            self.policy.permissions_for(Role.ADMIN),
            all_permissions,
        )

    def test_student_is_allowed_to_view_schedule(self) -> None:
        result = self.policy.is_allowed(
            self.student,
            Permission.VIEW_SCHEDULE,
        )

        self.assertTrue(result)

    def test_student_is_not_allowed_to_manage_users(self) -> None:
        result = self.policy.is_allowed(
            self.student,
            Permission.MANAGE_USERS,
        )

        self.assertFalse(result)

    def test_require_allows_permitted_action(self) -> None:
        result = self.policy.require(
            self.student,
            Permission.VIEW_FILES,
        )

        self.assertIsNone(result)

    def test_require_rejects_forbidden_action(self) -> None:
        with self.assertRaises(AccessDeniedError) as context:
            self.policy.require(
                self.student,
                Permission.MANAGE_USERS,
            )

        self.assertEqual(
            context.exception.permission,
            Permission.MANAGE_USERS,
        )

    def test_reject_invalid_role_type(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            self.policy.permissions_for(
                "student"  # type: ignore[arg-type]
            )

    def test_reject_invalid_user_type(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            self.policy.is_allowed(
                "student",  # type: ignore[arg-type]
                Permission.VIEW_SCHEDULE,
            )

    def test_reject_invalid_permission_type(self) -> None:
        with self.assertRaises(InvalidUserStateError):
            self.policy.is_allowed(
                self.student,
                "view_schedule",  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main()