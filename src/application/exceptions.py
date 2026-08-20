"""Application-layer exceptions."""


class ApplicationError(Exception):
    """Base exception for application errors."""


class UserNotFoundError(ApplicationError):
    """Raised when a requested user does not exist."""


class AccessCodeGenerationError(ApplicationError):
    """Raised when a unique access code cannot be generated."""

class InvalidAccessCodeInputError(ApplicationError):
    """Raised when a plain access code has an invalid format."""


class AccessCodeNotFoundError(ApplicationError):
    """Raised when an access code cannot be found."""


class UserAlreadyRegisteredError(ApplicationError):
    """Raised when a user already has a registered role."""