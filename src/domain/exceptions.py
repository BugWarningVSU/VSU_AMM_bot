"""Exceptions raised by domain rules."""


class DomainError(Exception):
    """Base exception for domain rule violations."""

class InvalidStudentGroupError(DomainError, ValueError):
    """Raised when student group data is invalid."""