# -*- coding: utf-8 -*-
"""API-specific exception types.

Controllers catch these and convert them into the unified JSON error envelope.
"""

from __future__ import annotations


class ApiError(Exception):
    """Base class for all REST API errors."""

    def __init__(self, message: str, http_status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.http_status = http_status


class AuthenticationError(ApiError):
    """Raised when credentials or Bearer tokens are invalid."""

    def __init__(self, message: str = "Authentication failed.") -> None:
        super().__init__(message=message, http_status=401)


class AuthorizationError(ApiError):
    """Raised when the caller is authenticated but not allowed."""

    def __init__(self, message: str = "Access denied.") -> None:
        super().__init__(message=message, http_status=403)


class ValidationError(ApiError):
    """Raised when request headers or JSON payload fail validation."""

    def __init__(self, message: str = "Invalid request.") -> None:
        super().__init__(message=message, http_status=400)


class NotFoundError(ApiError):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str = "Resource not found.") -> None:
        super().__init__(message=message, http_status=404)
