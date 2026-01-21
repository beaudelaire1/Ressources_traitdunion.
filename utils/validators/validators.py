"""Custom validators for data validation.

This module provides validators for various data types including phone numbers,
credit cards, files, passwords, and more. Validators can be used in Django forms,
serializers, or standalone validation.

Example:
    >>> from utils.validators import validate_phone_number
    >>> from django.core.exceptions import ValidationError
    >>> 
    >>> try:
    ...     validate_phone_number("+1-555-123-4567")
    ... except ValidationError as e:
    ...     print(f"Invalid: {e}")
"""

import json
import re
from datetime import date
from pathlib import Path
from typing import Any

import requests
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.utils.translation import gettext_lazy as _
from PIL import Image


def validate_phone_number(value: str) -> None:
    """Validate phone number format.
    
    Validates international phone numbers in various formats including:
    - E.164 format: +12025551234
    - International format: +1 (202) 555-1234
    - National format: (202) 555-1234
    
    Args:
        value: Phone number string to validate.
        
    Raises:
        ValidationError: If phone number format is invalid.
        
    Example:
        >>> validate_phone_number("+1-202-555-1234")  # Valid
        >>> validate_phone_number("123")  # Raises ValidationError
    """
    # Remove common formatting characters
    cleaned = re.sub(r'[\s\-\(\)\.]', '', value)
    
    # Check if it starts with + for international format
    if cleaned.startswith('+'):
        # International format: +[country code][number]
        if not re.match(r'^\+\d{10,15}$', cleaned):
            raise ValidationError(
                _('Enter a valid international phone number (e.g., +1234567890).'),
                code='invalid_phone',
            )
    else:
        # National format: at least 10 digits
        if not re.match(r'^\d{10,15}$', cleaned):
            raise ValidationError(
                _('Enter a valid phone number with at least 10 digits.'),
                code='invalid_phone',
            )


def validate_credit_card(value: str) -> None:
    """Validate credit card number using Luhn algorithm.
    
    Validates credit card numbers for major card types (Visa, MasterCard,
    American Express, Discover) using the Luhn checksum algorithm.
    
    Args:
        value: Credit card number string to validate.
        
    Raises:
        ValidationError: If credit card number is invalid.
        
    Example:
        >>> validate_credit_card("4532015112830366")  # Valid Visa test card
        >>> validate_credit_card("1234567890123456")  # Raises ValidationError
    """
    # Remove spaces and dashes
    cleaned = re.sub(r'[\s\-]', '', value)
    
    # Check if contains only digits
    if not cleaned.isdigit():
        raise ValidationError(
            _('Credit card number must contain only digits.'),
            code='invalid_credit_card',
        )
    
    # Check length (13-19 digits for most cards)
    if not 13 <= len(cleaned) <= 19:
        raise ValidationError(
            _('Credit card number must be between 13 and 19 digits.'),
            code='invalid_credit_card',
        )
    
    # Luhn algorithm
    def luhn_checksum(card_number: str) -> bool:
        """Calculate Luhn checksum for credit card validation."""
        digits = [int(d) for d in card_number]
        checksum = 0
        
        # Process digits from right to left
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 1:  # Every second digit from the right
                digit *= 2
                if digit > 9:
                    digit -= 9
            checksum += digit
        
        return checksum % 10 == 0
    
    if not luhn_checksum(cleaned):
        raise ValidationError(
            _('Enter a valid credit card number.'),
            code='invalid_credit_card',
        )


def validate_postal_code(value: str, country: str = 'US') -> None:
    """Validate postal code format for different countries.
    
    Validates postal/ZIP codes for various countries including US, CA, UK, FR, DE.
    
    Args:
        value: Postal code string to validate.
        country: ISO country code (default: 'US').
        
    Raises:
        ValidationError: If postal code format is invalid for the country.
        
    Example:
        >>> validate_postal_code("90210", "US")  # Valid US ZIP
        >>> validate_postal_code("SW1A 1AA", "UK")  # Valid UK postcode
    """
    patterns = {
        'US': r'^\d{5}(-\d{4})?$',  # 12345 or 12345-6789
        'CA': r'^[A-Z]\d[A-Z]\s?\d[A-Z]\d$',  # A1A 1A1 or A1A1A1
        'UK': r'^[A-Z]{1,2}\d{1,2}[A-Z]?\s?\d[A-Z]{2}$',  # SW1A 1AA
        'FR': r'^\d{5}$',  # 75001
        'DE': r'^\d{5}$',  # 10115
        'AU': r'^\d{4}$',  # 2000
        'JP': r'^\d{3}-?\d{4}$',  # 100-0001
    }
    
    country = country.upper()
    pattern = patterns.get(country)
    
    if not pattern:
        raise ValidationError(
            _(f'Postal code validation not supported for country: {country}'),
            code='unsupported_country',
        )
    
    if not re.match(pattern, value.upper()):
        raise ValidationError(
            _(f'Enter a valid postal code for {country}.'),
            code='invalid_postal_code',
        )


def validate_file_size(file: UploadedFile, max_size_mb: float = 5.0) -> None:
    """Validate uploaded file size.
    
    Ensures that uploaded file does not exceed maximum size limit.
    
    Args:
        file: Uploaded file object.
        max_size_mb: Maximum file size in megabytes (default: 5.0).
        
    Raises:
        ValidationError: If file size exceeds maximum.
        
    Example:
        >>> validate_file_size(uploaded_file, max_size_mb=10.0)
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if file.size > max_size_bytes:
        raise ValidationError(
            _(f'File size must not exceed {max_size_mb} MB. '
              f'Current size: {file.size / (1024 * 1024):.2f} MB.'),
            code='file_too_large',
        )


def validate_file_extension(
    file: UploadedFile,
    allowed_extensions: list[str] | None = None,
) -> None:
    """Validate uploaded file extension.
    
    Ensures that uploaded file has an allowed extension.
    
    Args:
        file: Uploaded file object.
        allowed_extensions: List of allowed extensions (e.g., ['pdf', 'docx']).
                          If None, defaults to common document types.
        
    Raises:
        ValidationError: If file extension is not allowed.
        
    Example:
        >>> validate_file_extension(file, allowed_extensions=['jpg', 'png'])
    """
    if allowed_extensions is None:
        allowed_extensions = ['pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png']
    
    # Normalize extensions to lowercase
    allowed_extensions = [ext.lower().lstrip('.') for ext in allowed_extensions]
    
    # Get file extension
    file_ext = Path(file.name).suffix.lower().lstrip('.')
    
    if file_ext not in allowed_extensions:
        raise ValidationError(
            _(f'File extension "{file_ext}" is not allowed. '
              f'Allowed extensions: {", ".join(allowed_extensions)}.'),
            code='invalid_extension',
        )


def validate_image_dimensions(
    file: UploadedFile,
    min_width: int | None = None,
    min_height: int | None = None,
    max_width: int | None = None,
    max_height: int | None = None,
) -> None:
    """Validate image dimensions.
    
    Ensures that uploaded image meets dimension requirements.
    
    Args:
        file: Uploaded image file.
        min_width: Minimum width in pixels.
        min_height: Minimum height in pixels.
        max_width: Maximum width in pixels.
        max_height: Maximum height in pixels.
        
    Raises:
        ValidationError: If image dimensions are invalid.
        
    Example:
        >>> validate_image_dimensions(
        ...     image_file,
        ...     min_width=800,
        ...     min_height=600,
        ...     max_width=4000,
        ...     max_height=3000
        ... )
    """
    try:
        image = Image.open(file)
        width, height = image.size
        
        if min_width and width < min_width:
            raise ValidationError(
                _(f'Image width must be at least {min_width}px. Current: {width}px.'),
                code='image_too_narrow',
            )
        
        if min_height and height < min_height:
            raise ValidationError(
                _(f'Image height must be at least {min_height}px. Current: {height}px.'),
                code='image_too_short',
            )
        
        if max_width and width > max_width:
            raise ValidationError(
                _(f'Image width must not exceed {max_width}px. Current: {width}px.'),
                code='image_too_wide',
            )
        
        if max_height and height > max_height:
            raise ValidationError(
                _(f'Image height must not exceed {max_height}px. Current: {height}px.'),
                code='image_too_tall',
            )
        
    except (IOError, OSError) as e:
        raise ValidationError(
            _('Unable to read image file. File may be corrupted.'),
            code='invalid_image',
        ) from e
    finally:
        # Reset file pointer
        file.seek(0)


def validate_url_accessible(url: str, timeout: int = 5) -> None:
    """Validate that a URL is accessible.
    
    Performs a HEAD request to check if URL is accessible.
    
    Args:
        url: URL to validate.
        timeout: Request timeout in seconds (default: 5).
        
    Raises:
        ValidationError: If URL is not accessible.
        
    Example:
        >>> validate_url_accessible("https://example.com")
    """
    try:
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        if response.status_code >= 400:
            raise ValidationError(
                _(f'URL returned status code {response.status_code}.'),
                code='url_not_accessible',
            )
    except requests.RequestException as e:
        raise ValidationError(
            _(f'Unable to access URL: {str(e)}'),
            code='url_not_accessible',
        ) from e


def validate_strong_password(password: str) -> None:
    """Validate password strength.
    
    Ensures password meets security requirements:
    - At least 8 characters long
    - Contains uppercase and lowercase letters
    - Contains at least one digit
    - Contains at least one special character
    
    Args:
        password: Password string to validate.
        
    Raises:
        ValidationError: If password does not meet requirements.
        
    Example:
        >>> validate_strong_password("MyP@ssw0rd")  # Valid
        >>> validate_strong_password("weak")  # Raises ValidationError
    """
    if len(password) < 8:
        raise ValidationError(
            _('Password must be at least 8 characters long.'),
            code='password_too_short',
        )
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError(
            _('Password must contain at least one uppercase letter.'),
            code='password_no_uppercase',
        )
    
    if not re.search(r'[a-z]', password):
        raise ValidationError(
            _('Password must contain at least one lowercase letter.'),
            code='password_no_lowercase',
        )
    
    if not re.search(r'\d', password):
        raise ValidationError(
            _('Password must contain at least one digit.'),
            code='password_no_digit',
        )
    
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password):
        raise ValidationError(
            _('Password must contain at least one special character.'),
            code='password_no_special',
        )


def validate_age_range(
    birth_date: date,
    min_age: int | None = None,
    max_age: int | None = None,
) -> None:
    """Validate age is within specified range.
    
    Args:
        birth_date: Date of birth.
        min_age: Minimum age in years.
        max_age: Maximum age in years.
        
    Raises:
        ValidationError: If age is outside the specified range.
        
    Example:
        >>> from datetime import date
        >>> birth_date = date(2000, 1, 1)
        >>> validate_age_range(birth_date, min_age=18, max_age=100)
    """
    today = date.today()
    age = today.year - birth_date.year
    
    # Adjust if birthday hasn't occurred this year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    
    if min_age and age < min_age:
        raise ValidationError(
            _(f'Age must be at least {min_age} years. Current age: {age}.'),
            code='age_too_young',
        )
    
    if max_age and age > max_age:
        raise ValidationError(
            _(f'Age must not exceed {max_age} years. Current age: {age}.'),
            code='age_too_old',
        )


def validate_json_structure(
    value: str,
    required_keys: list[str] | None = None,
) -> None:
    """Validate JSON string structure.
    
    Validates that a string is valid JSON and optionally contains required keys.
    
    Args:
        value: JSON string to validate.
        required_keys: List of required keys in the JSON object.
        
    Raises:
        ValidationError: If JSON is invalid or missing required keys.
        
    Example:
        >>> json_str = '{"name": "John", "age": 30}'
        >>> validate_json_structure(json_str, required_keys=['name', 'age'])
    """
    try:
        data = json.loads(value)
    except json.JSONDecodeError as e:
        raise ValidationError(
            _(f'Invalid JSON format: {str(e)}'),
            code='invalid_json',
        ) from e
    
    if required_keys and isinstance(data, dict):
        missing_keys = set(required_keys) - set(data.keys())
        if missing_keys:
            raise ValidationError(
                _(f'JSON missing required keys: {", ".join(missing_keys)}'),
                code='missing_json_keys',
            )


# Django validator classes (for use in model fields)

class PhoneNumberValidator:
    """Django validator class for phone numbers.
    
    Example:
        >>> from django.db import models
        >>> class Contact(models.Model):
        ...     phone = models.CharField(
        ...         max_length=20,
        ...         validators=[PhoneNumberValidator()]
        ...     )
    """
    
    message = _('Enter a valid phone number.')
    code = 'invalid_phone'
    
    def __call__(self, value: str) -> None:
        validate_phone_number(value)


class CreditCardValidator:
    """Django validator class for credit card numbers.
    
    Example:
        >>> from django.db import models
        >>> class Payment(models.Model):
        ...     card_number = models.CharField(
        ...         max_length=19,
        ...         validators=[CreditCardValidator()]
        ...     )
    """
    
    message = _('Enter a valid credit card number.')
    code = 'invalid_credit_card'
    
    def __call__(self, value: str) -> None:
        validate_credit_card(value)


class FileSizeValidator:
    """Django validator class for file size.
    
    Example:
        >>> from django.db import models
        >>> class Document(models.Model):
        ...     file = models.FileField(
        ...         validators=[FileSizeValidator(max_size_mb=10)]
        ...     )
    """
    
    def __init__(self, max_size_mb: float = 5.0) -> None:
        self.max_size_mb = max_size_mb
    
    def __call__(self, value: UploadedFile) -> None:
        validate_file_size(value, self.max_size_mb)


class FileExtensionValidator:
    """Django validator class for file extensions.
    
    Example:
        >>> from django.db import models
        >>> class Document(models.Model):
        ...     file = models.FileField(
        ...         validators=[FileExtensionValidator(['pdf', 'docx'])]
        ...     )
    """
    
    def __init__(self, allowed_extensions: list[str]) -> None:
        self.allowed_extensions = allowed_extensions
    
    def __call__(self, value: UploadedFile) -> None:
        validate_file_extension(value, self.allowed_extensions)


class ImageDimensionsValidator:
    """Django validator class for image dimensions.
    
    Example:
        >>> from django.db import models
        >>> class Profile(models.Model):
        ...     avatar = models.ImageField(
        ...         validators=[ImageDimensionsValidator(
        ...             min_width=200,
        ...             min_height=200,
        ...             max_width=2000,
        ...             max_height=2000
        ...         )]
        ...     )
    """
    
    def __init__(
        self,
        min_width: int | None = None,
        min_height: int | None = None,
        max_width: int | None = None,
        max_height: int | None = None,
    ) -> None:
        self.min_width = min_width
        self.min_height = min_height
        self.max_width = max_width
        self.max_height = max_height
    
    def __call__(self, value: UploadedFile) -> None:
        validate_image_dimensions(
            value,
            self.min_width,
            self.min_height,
            self.max_width,
            self.max_height,
        )


class StrongPasswordValidator:
    """Django validator class for password strength.
    
    Example:
        >>> from django.contrib.auth.models import User
        >>> user = User(username='john')
        >>> user.set_password('MyP@ssw0rd')  # Uses password validators
    """
    
    def __call__(self, password: str) -> None:
        validate_strong_password(password)
    
    def get_help_text(self) -> str:
        return _(
            'Your password must contain at least 8 characters, including '
            'uppercase and lowercase letters, digits, and special characters.'
        )
