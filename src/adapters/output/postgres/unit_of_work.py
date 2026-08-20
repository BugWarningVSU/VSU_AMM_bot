"""PostgreSQL implementation of UnitOfWork."""

from collections.abc import Callable
from types import TracebackType

from psycopg import Connection

from src.adapters.output.postgres.repositories.access_code_repository import (
    PostgresAccessCodeRepository,
)
from src.adapters.output.postgres.repositories.user_repository import (
    PostgresUserRepository,
)
from src.application.ports.unit_of_work import UnitOfWork


class PostgresUnitOfWork(UnitOfWork):
    """Manage PostgreSQL repositories in one transaction."""

    def __init__(
        self,
        connection_factory: Callable[[], Connection],
    ) -> None:
        self.__connection_factory = connection_factory
        self.__connection: Connection | None = None
        self.__users: PostgresUserRepository | None = None
        self.__access_codes: (
            PostgresAccessCodeRepository | None
        ) = None

    @property
    def users(self) -> PostgresUserRepository:
        """Return the user repository for the active transaction."""

        if self.__users is None:
            raise RuntimeError(
                "UnitOfWork не находится внутри блока with"
            )

        return self.__users

    @property
    def access_codes(
        self,
    ) -> PostgresAccessCodeRepository:
        """Return the access-code repository."""

        if self.__access_codes is None:
            raise RuntimeError(
                "UnitOfWork не находится внутри блока with"
            )

        return self.__access_codes

    def __enter__(self) -> "PostgresUnitOfWork":
        """Open a new PostgreSQL connection and transaction."""

        if self.__connection is not None:
            raise RuntimeError(
                "UnitOfWork уже находится внутри блока with"
            )

        connection = self.__connection_factory()

        self.__connection = connection
        self.__users = PostgresUserRepository(
            connection
        )
        self.__access_codes = (
            PostgresAccessCodeRepository(
                connection
            )
        )

        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Rollback unfinished work and close the connection."""

        connection = self.__connection

        if connection is None:
            return

        try:
            connection.rollback()
        finally:
            connection.close()
            self.__connection = None
            self.__users = None
            self.__access_codes = None

    def commit(self) -> None:
        """Commit the current transaction."""

        if self.__connection is None:
            raise RuntimeError(
                "Нельзя выполнить commit вне блока with"
            )

        self.__connection.commit()

    def rollback(self) -> None:
        """Rollback the current transaction."""

        if self.__connection is None:
            raise RuntimeError(
                "Нельзя выполнить rollback вне блока with"
            )

        self.__connection.rollback()