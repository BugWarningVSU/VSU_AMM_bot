"""Repository contract for users."""

from abc import ABC, abstractmethod

from src.domain.entities.user import User


class UserRepository(ABC):
    """Interface for storing and retrieving users."""

    @abstractmethod
    def get_by_chat_id(self, chat_id: int) -> User | None:
        """Return a user by Telegram chat ID or None."""

        raise NotImplementedError

    @abstractmethod
    def add(self, user: User) -> None:
        """Save a new user."""

        raise NotImplementedError

    @abstractmethod
    def update(self, user: User) -> None:
        """Save changes made to an existing user."""

        raise NotImplementedError