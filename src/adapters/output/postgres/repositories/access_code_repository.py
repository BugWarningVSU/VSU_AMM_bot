"""PostgreSQL implementation of AccessCodeRepository."""

from psycopg import Connection
from psycopg.rows import dict_row

from src.adapters.output.postgres.mappers.access_code_mapper import (
    AccessCodeMapper,
)
from src.adapters.output.postgres.mappers.student_group_mapper import (
    StudentGroupMapper,
)
from src.application.exceptions import AccessCodeNotFoundError
from src.application.ports.repositories.access_code_repository import (
    AccessCodeRepository,
)
from src.domain.entities.access_code import AccessCode
from src.domain.value_objects.student_group import StudentGroup


class PostgresAccessCodeRepository(AccessCodeRepository):
    """Store and retrieve access codes using PostgreSQL."""

    def __init__(
        self,
        connection: Connection,
    ) -> None:
        self.__connection = connection

    def add(
        self,
        access_code: AccessCode,
    ) -> None:
        """Insert a new access code."""

        group_id = self.__get_or_create_group_id(
            access_code.group
        )
        parameters = AccessCodeMapper.to_parameters(
            access_code,
            group_id=group_id,
        )

        query = """
            INSERT INTO access_codes (
                code_hash,
                group_id,
                created_by,
                created_at,
                expires_at,
                used_by,
                used_at
            )
            VALUES (
                %(code_hash)s,
                %(group_id)s,
                %(created_by)s,
                %(created_at)s,
                %(expires_at)s,
                %(used_by)s,
                %(used_at)s
            )
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                parameters,
            )

    def get_by_hash(
        self,
        code_hash: str,
    ) -> AccessCode | None:
        """Return and lock an access code by its hash."""

        query = """
            SELECT
                ac.id,
                ac.code_hash,
                ac.created_by,
                ac.created_at,
                ac.expires_at,
                ac.used_by,
                ac.used_at,
                g.course AS group_course,
                g.direction AS group_direction,
                g.group_number AS group_group_number
            FROM access_codes AS ac
            INNER JOIN student_groups AS g
                ON g.id = ac.group_id
            WHERE ac.code_hash = %s
            FOR UPDATE OF ac
        """

        with self.__connection.cursor(
            row_factory=dict_row
        ) as cursor:
            cursor.execute(
                query,
                (code_hash,),
            )
            row = cursor.fetchone()

        if row is None:
            return None

        return AccessCodeMapper.from_row(row)

    def update(
        self,
        access_code: AccessCode,
    ) -> None:
        """Update an existing access code."""

        if access_code.id is None:
            raise ValueError(
                "Нельзя обновить AccessCode без id"
            )

        group_id = self.__get_or_create_group_id(
            access_code.group
        )
        parameters = AccessCodeMapper.to_parameters(
            access_code,
            group_id=group_id,
        )

        query = """
            UPDATE access_codes
            SET
                code_hash = %(code_hash)s,
                group_id = %(group_id)s,
                created_by = %(created_by)s,
                created_at = %(created_at)s,
                expires_at = %(expires_at)s,
                used_by = %(used_by)s,
                used_at = %(used_at)s
            WHERE id = %(id)s
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                parameters,
            )

            if cursor.rowcount == 0:
                raise AccessCodeNotFoundError(
                    f"Код доступа с id="
                    f"{access_code.id} не найден"
                )

    def exists_by_hash(
        self,
        code_hash: str,
    ) -> bool:
        """Return whether an access-code hash exists."""

        query = """
            SELECT EXISTS (
                SELECT 1
                FROM access_codes
                WHERE code_hash = %s
            )
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                (code_hash,),
            )
            row = cursor.fetchone()

        if row is None:
            raise RuntimeError(
                "PostgreSQL не вернул результат EXISTS"
            )

        return bool(row[0])

    def __get_or_create_group_id(
        self,
        group: StudentGroup,
    ) -> int:
        """Return the database ID of a StudentGroup."""

        course, direction, group_number = (
            StudentGroupMapper.to_values(group)
        )

        query = """
            INSERT INTO student_groups (
                course,
                direction,
                group_number
            )
            VALUES (%s, %s, %s)
            ON CONFLICT (
                course,
                direction,
                group_number
            )
            DO UPDATE
            SET course = EXCLUDED.course
            RETURNING id
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                (
                    course,
                    direction,
                    group_number,
                ),
            )
            row = cursor.fetchone()

        if row is None:
            raise RuntimeError(
                "PostgreSQL не вернул id учебной группы"
            )

        return int(row[0])