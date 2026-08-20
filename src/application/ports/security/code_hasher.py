"""Contract for hashing and verifying access codes."""

from abc import ABC, abstractmethod


class CodeHasher(ABC):
    """Interface for secure access-code hashing."""

    @abstractmethod
    def hash_code(self, raw_code: str) -> str:
        """Create a secure hash from a plain access code."""

        raise NotImplementedError

    @abstractmethod
    def verify(
        self,
        raw_code: str,
        code_hash: str,
    ) -> bool:
        """Check whether a plain code matches the stored hash."""

        raise NotImplementedError