"""Contract for generating student access codes."""

from abc import ABC, abstractmethod


class AccessCodeGenerator(ABC):
    """Interface for generating random access codes."""

    @abstractmethod
    def generate(self) -> str:
        """Generate and return a new plain access code."""

        raise NotImplementedError