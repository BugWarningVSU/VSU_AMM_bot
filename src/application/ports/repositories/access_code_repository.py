from abc import ABC, abstractmethod

from src.domain.entities.access_code import AccessCode


class AccessCodeRepository(ABC):
    @abstractmethod
    def add(self, access_code: AccessCode) -> None:
        """Adds a new access code to the repository."""
        raise NotImplementedError
    @abstractmethod
    def get_by_hash(self, code_hash: str) -> AccessCode | None:
        """Retrieves an access code by its hash."""
        raise NotImplementedError
    @abstractmethod
    def update(self, access_code: AccessCode) -> None:
        """Updates an existing access code in the repository."""
        raise NotImplementedError
    @abstractmethod
    def exists_by_hash(self, code_hash: str) -> bool:
        """Checks if an access code with the given hash exists in the repository."""
        raise NotImplementedError