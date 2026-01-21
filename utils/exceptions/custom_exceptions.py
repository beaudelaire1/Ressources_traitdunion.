"""Custom exception classes for the application.

This module defines a hierarchy of custom exceptions that provide more
specific error handling capabilities throughout the application.

Example:
    >>> from utils.exceptions import ValidationException
    >>> raise ValidationException("Invalid phone number format")
"""

from typing import Any


class BaseAppException(Exception):
    """Base exception class for all application-specific exceptions.
    
    All custom exceptions should inherit from this class to allow
    for easy identification and handling of application-specific errors.
    
    Attributes:
        message: Human-readable error message.
        code: Optional error code for API responses.
        details: Additional context about the error.
    """
    
    def __init__(
        self,
        message: str,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize the exception.
        
        Args:
            message: Human-readable error message.
            code: Optional error code for API responses.
            details: Additional context about the error.
        """
        self.message = message
        self.code = code or self.__class__.__name__
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self) -> str:
        """Return string representation of the exception."""
        if self.details:
            return f"{self.message} (Details: {self.details})"
        return self.message
    
    def to_dict(self) -> dict[str, Any]:
        """Convert exception to dictionary for API responses.
        
        Returns:
            Dictionary containing error information.
        """
        return {
            "error": self.code,
            "message": self.message,
            "details": self.details,
        }


class ValidationException(BaseAppException):
    """Exception raised when data validation fails.
    
    Use this exception when input data does not meet validation requirements.
    
    Example:
        >>> if not is_valid_email(email):
        ...     raise ValidationException(
        ...         "Invalid email format",
        ...         details={"field": "email", "value": email}
        ...     )
    """
    pass


class FileProcessingException(BaseAppException):
    """Exception raised when file processing fails.
    
    Use this exception for errors during file upload, processing,
    or manipulation operations.
    
    Example:
        >>> if file_size > MAX_SIZE:
        ...     raise FileProcessingException(
        ...         "File size exceeds maximum allowed",
        ...         details={"max_size": MAX_SIZE, "actual_size": file_size}
        ...     )
    """
    pass


class FormattingException(BaseAppException):
    """Exception raised when data formatting fails.
    
    Use this exception when unable to format data into the required format.
    
    Example:
        >>> try:
        ...     formatted = format_currency(value, currency_code)
        ... except ValueError:
        ...     raise FormattingException("Unable to format currency value")
    """
    pass


class AuthenticationException(BaseAppException):
    """Exception raised when authentication fails.
    
    Use this exception when user credentials are invalid or authentication
    mechanism fails.
    
    Example:
        >>> if not verify_password(password, user.password_hash):
        ...     raise AuthenticationException("Invalid credentials")
    """
    pass


class AuthorizationException(BaseAppException):
    """Exception raised when authorization fails.
    
    Use this exception when an authenticated user lacks permission to
    perform an action.
    
    Example:
        >>> if not user.has_permission('delete_post'):
        ...     raise AuthorizationException(
        ...         "User not authorized to delete posts"
        ...     )
    """
    pass


class ResourceNotFoundException(BaseAppException):
    """Exception raised when a requested resource is not found.
    
    Use this exception when a database query or resource lookup fails
    to find the requested item.
    
    Example:
        >>> user = User.objects.filter(id=user_id).first()
        >>> if not user:
        ...     raise ResourceNotFoundException(
        ...         f"User with id {user_id} not found"
        ...     )
    """
    pass


class DuplicateResourceException(BaseAppException):
    """Exception raised when attempting to create a duplicate resource.
    
    Use this exception when a unique constraint would be violated.
    
    Example:
        >>> if User.objects.filter(email=email).exists():
        ...     raise DuplicateResourceException(
        ...         "User with this email already exists",
        ...         details={"field": "email"}
        ...     )
    """
    pass


class ExternalServiceException(BaseAppException):
    """Exception raised when an external service call fails.
    
    Use this exception when interacting with third-party APIs or services
    that fail or return errors.
    
    Example:
        >>> response = requests.get(api_url)
        >>> if response.status_code >= 500:
        ...     raise ExternalServiceException(
        ...         "Payment gateway unavailable",
        ...         details={"service": "stripe", "status": response.status_code}
        ...     )
    """
    pass
