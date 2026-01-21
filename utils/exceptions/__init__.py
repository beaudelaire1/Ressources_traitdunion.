"""Custom exceptions module.

This module provides custom exception classes used throughout the application.
"""

from .custom_exceptions import (
    BaseAppException,
    ValidationException,
    FileProcessingException,
    FormattingException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    DuplicateResourceException,
    ExternalServiceException,
)

__all__ = [
    "BaseAppException",
    "ValidationException",
    "FileProcessingException",
    "FormattingException",
    "AuthenticationException",
    "AuthorizationException",
    "ResourceNotFoundException",
    "DuplicateResourceException",
    "ExternalServiceException",
]
