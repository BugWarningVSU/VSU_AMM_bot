import unittest
from datetime import datetime, timedelta, timezone

from src.adapters.output.postgres.mappers.access_code_mapper import (
    AccessCodeMapper,
)
from src.domain.entities.access_code import AccessCode
from src.domain.value_objects.student_group import StudentGroup


class TestAccessCodeMapper(unittest.TestCase):
    def setUp(self) -> None:
        self.created_at = datetime(
            2026,
            8,
            11,
            12,
            0,
            tzinfo=timezone.utc,
        )
        self.expires_at = (
            self.created_at + timedelta(hours=24)
        )
        self.group = StudentGroup(
            1,
            "ПМИ",
            "1",
        )

    def create_row(self) -> dict[str, object]:
        return {
            "id": 10,
            "code_hash": "a" * 64,
            "created_by": 100,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "used_by": None,
            "used_at": None,
            "group_course": 1,
            "group_direction": "ПМИ",
            "group_group_number": "1",
        }

    def test_create_unused_access_code_from_row(
        self,
    ) -> None:
        access_code = AccessCodeMapper.from_row(
            self.create_row()
        )

        self.assertEqual(access_code.id, 10)
        self.assertEqual(
            access_code.code_hash,
            "a" * 64,
        )
        self.assertEqual(
            access_code.group,
            self.group,
        )
        self.assertEqual(access_code.created_by, 100)
        self.assertEqual(
            access_code.created_at,
            self.created_at,
        )
        self.assertEqual(
            access_code.expires_at,
            self.expires_at,
        )
        self.assertIsNone(access_code.used_by)
        self.assertIsNone(access_code.used_at)

    def test_create_used_access_code_from_row(
        self,
    ) -> None:
        row = self.create_row()
        used_at = self.created_at + timedelta(hours=1)
        row["used_by"] = 200
        row["used_at"] = used_at

        access_code = AccessCodeMapper.from_row(row)

        self.assertEqual(access_code.used_by, 200)
        self.assertEqual(access_code.used_at, used_at)

    def test_access_code_is_converted_to_parameters(
        self,
    ) -> None:
        access_code = AccessCode(
            code_hash="b" * 64,
            group=self.group,
            created_by=100,
            created_at=self.created_at,
            expires_at=self.expires_at,
        )

        parameters = AccessCodeMapper.to_parameters(
            access_code,
            group_id=5,
        )

        self.assertIsNone(parameters["id"])
        self.assertEqual(
            parameters["code_hash"],
            "b" * 64,
        )
        self.assertEqual(parameters["group_id"], 5)
        self.assertEqual(parameters["created_by"], 100)
        self.assertIsNone(parameters["used_by"])
        self.assertIsNone(parameters["used_at"])

    def test_row_without_group_is_rejected(self) -> None:
        row = self.create_row()
        row["group_course"] = None
        row["group_direction"] = None
        row["group_group_number"] = None

        with self.assertRaises(ValueError):
            AccessCodeMapper.from_row(row)

    def test_invalid_access_code_type_is_rejected(
        self,
    ) -> None:
        with self.assertRaises(TypeError):
            AccessCodeMapper.to_parameters(
                "not-an-access-code",
                group_id=5,
            )

    def test_invalid_group_id_is_rejected(self) -> None:
        access_code = AccessCode(
            code_hash="b" * 64,
            group=self.group,
            created_by=100,
            created_at=self.created_at,
            expires_at=self.expires_at,
        )

        invalid_values = (None, 0, -1, True, "5")

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    AccessCodeMapper.to_parameters(
                        access_code,
                        group_id=value,
                    )


if __name__ == "__main__":
    unittest.main()
    