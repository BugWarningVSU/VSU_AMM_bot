"""Exceptions raised by domain rules."""


class DomainError(Exception):
    """Base exception for domain rule violations."""

class InvalidStudentGroupError(DomainError, ValueError):
    """Raised when student group data is invalid."""

class InvalidUserStateError(DomainError, ValueError):
    """Raised when user data violates domain rules."""


class InvalidSubgroupError(InvalidUserStateError):
    """Raised when a user has an invalid subgroup."""