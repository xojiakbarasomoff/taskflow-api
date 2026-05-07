"""Domain-level exceptions, mapped to HTTP responses by handlers in main.py."""

from typing import Any


class TaskFlowError(Exception):
    """Base class for all application exceptions."""

    status_code: int = 500
    default_message: str = "Internal server error"

    def __init__(self, message: str | None = None, details: dict[str, Any] | None = None) -> None:
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(TaskFlowError):
    status_code = 404
    default_message = "Resource not found"


class PermissionDeniedError(TaskFlowError):
    status_code = 403
    default_message = "You do not have permission to perform this action"


class AuthenticationError(TaskFlowError):
    status_code = 401
    default_message = "Authentication failed"


class ConflictError(TaskFlowError):
    """For unique-constraint violations like a duplicate email."""

    status_code = 409
    default_message = "Resource already exists"


class ValidationError(TaskFlowError):
    status_code = 422
    default_message = "Validation failed"
