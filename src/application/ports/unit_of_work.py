"""Unit of Work contract."""

from abc import ABC, abstractmethod
from types import TracebackType

from src.application.ports.repositories.access_code_repository import (
    AccessCodeRepository,
)
from src.application.ports.repositories.user_repository import UserRepository


class UnitOfWork(ABC):
    """Manage repositories within one transaction."""

    @property
    @abstractmethod
    def users(self) -> UserRepository:
        """Return the user repository."""

        raise NotImplementedError

    @property
    @abstractmethod
    def access_codes(self) -> AccessCodeRepository:
        """Return the access-code repository."""

        raise NotImplementedError

    def __enter__(self) -> "UnitOfWork":
        """Start a unit-of-work context."""

        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Rollback uncommitted changes when leaving the context."""

        self.rollback()

    @abstractmethod
    def commit(self) -> None:
        """Commit all changes made during the transaction."""

        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        """Rollback all uncommitted changes."""

        raise NotImplementedError