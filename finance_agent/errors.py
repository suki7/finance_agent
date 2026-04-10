"""Application error definitions."""

from __future__ import annotations


class AppError(Exception):
    """Base application error with machine-readable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class ValidationError(AppError):
    """User input validation error."""


class CoreCompatibilityError(AppError):
    """format_agent-core compatibility error."""


class IngestionError(AppError):
    """Data ingestion error."""


class EmailError(AppError):
    """Email delivery error."""


class TemporaryEmailError(EmailError):
    """Retryable email error."""


class PermanentEmailError(EmailError):
    """Non-retryable email error."""
