"""Exceptions raised by domain rules."""


class DomainError(Exception):
    """Base exception for domain rule violations."""

class InvalidStudentGroupError(DomainError, ValueError):
    """Raised when student group data is invalid."""

class InvalidUserStateError(DomainError, ValueError):
    """Raised when user data violates domain rules."""


class InvalidSubgroupError(InvalidUserStateError):
    """Raised when a user has an invalid subgroup."""

class AccessDeniedError(DomainError):
    """Raised when a user does not have the required permission."""

    def __init__(self, permission: object) -> None:
        self.permission = permission
        super().__init__(
            f"Недостаточно прав для выполнения: {permission}"
        )

class InvalidAccessCodeError(DomainError, ValueError):
    """Raised when access code data is invalid."""


class AccessCodeExpiredError(InvalidAccessCodeError):
    """Raised when an expired access code is used."""


class AccessCodeAlreadyUsedError(InvalidAccessCodeError):
    """Raised when an access code is used more than once."""

class ApplicationError(Exception):
    """Base exception for application-layer errors."""


class UserNotFoundError(ApplicationError):
    """Raised when a requested user does not exist."""


class AccessCodeGenerationError(ApplicationError):
    """Raised when a unique access code cannot be generated."""