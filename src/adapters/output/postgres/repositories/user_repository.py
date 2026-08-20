"""PostgreSQL implementation of UserRepository."""

from psycopg import Connection
from psycopg.rows import dict_row

from src.adapters.output.postgres.mappers.student_group_mapper import (
    StudentGroupMapper,
)
from src.adapters.output.postgres.mappers.user_mapper import (
    UserMapper,
)
from src.application.exceptions import UserNotFoundError
from src.application.ports.repositories.user_repository import (
    UserRepository,
)
from src.domain.entities.user import User
from src.domain.value_objects.student_group import StudentGroup


class PostgresUserRepository(UserRepository):
    """Store and retrieve users using PostgreSQL."""

    def __init__(
        self,
        connection: Connection,
    ) -> None:
        self.__connection = connection

    def get_by_chat_id(
        self,
        chat_id: int,
    ) -> User | None:
        """Return a user by Telegram chat ID."""

        query = """
            SELECT
                u.chat_id,
                u.username,
                u.role,
                u.subgroup,
                u.newsletter_enabled,
                g.course AS group_course,
                g.direction AS group_direction,
                g.group_number AS group_group_number
            FROM users AS u
            LEFT JOIN student_groups AS g
                ON g.id = u.group_id
            WHERE u.chat_id = %s
        """

        with self.__connection.cursor(
            row_factory=dict_row
        ) as cursor:
            cursor.execute(
                query,
                (chat_id,),
            )
            row = cursor.fetchone()

        if row is None:
            return None

        return UserMapper.from_row(row)

    def add(
        self,
        user: User,
    ) -> None:
        """Insert a new user."""

        group_id = self.__get_or_create_group_id(
            user.group
        )
        parameters = UserMapper.to_parameters(
            user,
            group_id=group_id,
        )

        query = """
            INSERT INTO users (
                chat_id,
                username,
                role,
                group_id,
                subgroup,
                newsletter_enabled
            )
            VALUES (
                %(chat_id)s,
                %(username)s,
                %(role)s,
                %(group_id)s,
                %(subgroup)s,
                %(newsletter_enabled)s
            )
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                parameters,
            )

    def update(
        self,
        user: User,
    ) -> None:
        """Update an existing user."""

        group_id = self.__get_or_create_group_id(
            user.group
        )
        parameters = UserMapper.to_parameters(
            user,
            group_id=group_id,
        )

        query = """
            UPDATE users
            SET
                username = %(username)s,
                role = %(role)s,
                group_id = %(group_id)s,
                subgroup = %(subgroup)s,
                newsletter_enabled = %(newsletter_enabled)s
            WHERE chat_id = %(chat_id)s
        """

        with self.__connection.cursor() as cursor:
            cursor.execute(
                query,
                parameters,
            )

            if cursor.rowcount == 0:
                raise UserNotFoundError(
                    f"Пользователь с chat_id="
                    f"{user.chat_id} не найден"
                )

    def __get_or_create_group_id(
        self,
        group: StudentGroup | None,
    ) -> int | None:
        """Return the database ID of a StudentGroup."""

        if group is None:
            return None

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