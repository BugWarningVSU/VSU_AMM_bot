from .base import DomainError


class DeliveryAlreadySentError(DomainError):
    """Raised when an already delivered post is processed again."""


class DeliveryAttemptsExceededError(DomainError):
    """Raised when a delivery has no retry attempts remaining."""
