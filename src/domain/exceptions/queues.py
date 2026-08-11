from .base import DomainError


class QueueClosedError(DomainError):
    """Raised when an operation attempts to change a closed queue."""


class UserAlreadyInQueueError(DomainError):
    """Raised when a user attempts to join the same queue twice."""


class UserNotInQueueError(DomainError):
    """Raised when an operation targets a user outside the queue."""


class InvalidQueuePositionError(DomainError):
    """Raised when a member cannot move beyond a queue boundary."""
