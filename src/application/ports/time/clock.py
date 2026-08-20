"""Application clock contract."""

from abc import ABC, abstractmethod
from datetime import datetime


class Clock(ABC):
    """Interface for obtaining the current time."""

    @abstractmethod
    def now(self) -> datetime:
        """Return the current timezone-aware date and time."""

        raise NotImplementedError