"""Utils package for Django application.

This package provides utility functions and classes for common operations including:
- Custom validators for data validation
- Date and currency formatters
- String and file manipulation helpers
- Custom exception classes

Example:
    >>> from utils.validators import validate_phone_number
    >>> from utils.formatters import format_currency
    >>> from utils.helpers import slugify_text
"""

__version__ = "1.0.0"
__all__ = [
    "validators",
    "formatters",
    "helpers",
    "exceptions",
]
