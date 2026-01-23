# Utils Package Documentation

A comprehensive utility package for Django applications providing validators, formatters, helpers, and custom exceptions.

## 📦 Package Structure

```
utils/
├── __init__.py
├── validators/
│   ├── __init__.py
│   └── validators.py              # Custom validators
├── formatters/
│   ├── __init__.py
│   ├── date_formatter.py          # Date formatting utilities
│   └── currency_formatter.py      # Currency formatting utilities
├── helpers/
│   ├── __init__.py
│   ├── string_helpers.py          # String manipulation helpers
│   └── file_helpers.py            # File handling helpers
├── email/
│   ├── __init__.py
│   ├── backends.py                # Email sending via Brevo API
│   └── README.md                  # Email module documentation
└── exceptions/
    ├── __init__.py
    └── custom_exceptions.py       # Custom exception classes
```

## 🚀 Quick Start

### Validators

```python
from utils.validators import (
    validate_phone_number,
    validate_credit_card,
    validate_strong_password,
    PhoneNumberValidator,
)
from django.core.exceptions import ValidationError

# Validate phone number
try:
    validate_phone_number("+1-555-123-4567")
except ValidationError as e:
    print(f"Invalid: {e}")

# Use in Django models
from django.db import models

class Contact(models.Model):
    phone = models.CharField(
        max_length=20,
        validators=[PhoneNumberValidator()]
    )
```

### Date Formatters

```python
from utils.formatters import (
    format_date,
    format_datetime,
    format_relative_time,
    format_time_ago,
)
from datetime import datetime, timedelta

# Format dates
now = datetime.now()
print(format_date(now, 'long'))  # January 15, 2024

# Relative time
past = now - timedelta(hours=2)
print(format_relative_time(past))  # 2 hours ago
print(format_time_ago(past))  # 2 hours ago
```

### Currency Formatters

```python
from utils.formatters import (
    format_currency,
    parse_currency,
    get_currency_symbol,
)

# Format currency
print(format_currency(1234.56, 'USD'))  # $1,234.56
print(format_currency(1234.56, 'EUR', symbol_position='after'))  # 1,234.56€
print(format_currency(1234, 'JPY'))  # ¥1,234

# Parse currency
amount = parse_currency('$1,234.56')  # Decimal('1234.56')

# Get symbol
print(get_currency_symbol('GBP'))  # £
```

### String Helpers

```python
from utils.helpers import (
    truncate_text,
    slugify_text,
    strip_html,
    pluralize,
    camel_to_snake,
    snake_to_camel,
    mask_sensitive_data,
)

# Truncate text
print(truncate_text("This is a long text", max_length=10))  # This is...

# Slugify
print(slugify_text("Hello World!"))  # hello-world

# Strip HTML
print(strip_html('<p>Hello <strong>World</strong>!</p>'))  # Hello World!

# Pluralize
print(pluralize('cat', 2))  # cats
print(pluralize('child', 2, 'children'))  # children

# Case conversion
print(camel_to_snake('camelCase'))  # camel_case
print(snake_to_camel('snake_case'))  # snakeCase

# Mask sensitive data
print(mask_sensitive_data('john@example.com', mask_type='email'))  # j***@example.com
print(mask_sensitive_data('4532015112830366', mask_type='credit_card'))  # ************0366
```

### File Helpers

```python
from utils.helpers import (
    handle_file_upload,
    validate_uploaded_file,
    optimize_image,
    generate_unique_filename,
    FileUploadHandler,
)

# Handle file upload
result = handle_file_upload(
    uploaded_file,
    upload_path='documents/',
    allowed_extensions=['pdf', 'docx'],
    max_size_mb=10,
    generate_unique_name=True,
)

if result['success']:
    print(f"File uploaded: {result['url']}")

# Use FileUploadHandler class
handler = FileUploadHandler(
    upload_path='images/',
    allowed_extensions=['jpg', 'png', 'webp'],
    max_size_mb=5,
    optimize_images=True,
)

result = handler.handle(uploaded_file)
```

### Custom Exceptions

```python
from utils.exceptions import (
    ValidationException,
    FileProcessingException,
    ResourceNotFoundException,
)

# Raise custom exceptions
if not is_valid:
    raise ValidationException(
        "Invalid data format",
        details={'field': 'email', 'value': email}
    )

# Catch and handle
try:
    result = process_file(file)
except FileProcessingException as e:
    print(f"Error: {e.message}")
    print(f"Details: {e.details}")
    # Convert to dict for API response
    error_response = e.to_dict()
```

## 📋 Features

### Validators (`utils.validators`)

- **Phone Number Validation**: International and national formats
- **Credit Card Validation**: Luhn algorithm for major card types
- **Postal Code Validation**: Multiple country formats (US, CA, UK, FR, DE, etc.)
- **File Validation**: Size, extension, image dimensions
- **Password Strength**: Uppercase, lowercase, digits, special characters
- **Age Range**: Birth date validation
- **JSON Structure**: Valid JSON with required keys
- **URL Accessibility**: Check if URL is accessible

### Date Formatters (`utils.formatters.date_formatter`)

- **Multiple Formats**: short, medium, long, full, ISO
- **Timezone Support**: Convert to specific timezones
- **Relative Time**: "2 hours ago", "in 3 days"
- **Time Ago**: Natural language past tense
- **Parse Dates**: Multiple format detection

### Currency Formatters (`utils.formatters.currency_formatter`)

- **Format Currency**: With symbols, thousand separators, decimal places
- **Parse Currency**: Handle various formats (US, European)
- **Currency Symbols**: 25+ major currencies
- **Currency Conversion**: Simple conversion with exchange rates
- **No-Decimal Currencies**: Automatic handling (JPY, KRW, etc.)

### String Helpers (`utils.helpers.string_helpers`)

- **Truncate**: With word preservation
- **Slugify**: URL-friendly slugs with Unicode support
- **Strip HTML**: Remove tags and scripts
- **Pluralize**: Simple English pluralization
- **Case Conversion**: camelCase ↔ snake_case
- **Extract URLs**: Find all URLs in text
- **Mask Data**: Email, phone, credit card, generic
- **Random Strings**: Configurable character sets

### File Helpers (`utils.helpers.file_helpers`)

- **File Upload**: Complete upload handling with validation
- **File Validation**: Extension, size, type checks
- **Image Optimization**: Resize and compress images
- **Unique Filenames**: UUID-based naming
- **File Hash**: MD5, SHA256, etc.
- **Size Display**: Human-readable file sizes
- **FileUploadHandler**: Class-based upload handling

### Custom Exceptions (`utils.exceptions`)

- **BaseAppException**: Base exception with code and details
- **ValidationException**: Data validation failures
- **FileProcessingException**: File operation errors
- **FormattingException**: Data formatting errors
- **AuthenticationException**: Authentication failures
- **AuthorizationException**: Permission denials
- **ResourceNotFoundException**: Missing resources
- **DuplicateResourceException**: Unique constraint violations
- **ExternalServiceException**: Third-party service errors

### Email Service (`utils.email`)

- **Brevo Integration**: Send emails via Brevo (ex-Sendinblue) API
- **Transactional Emails**: Reliable email delivery with tracking
- **Template Support**: Django templates and Brevo templates
- **Attachments**: Support for PDF, images, and other files
- **Fallback**: Django EmailMessage fallback if Brevo not configured
- **Development Mode**: Console output in DEBUG mode

For detailed documentation, see [Email Module README](email/README.md)

Quick example:
```python
from ressources_traitdunion.utils.email import send_transactional_email

result = send_transactional_email(
    to_email='client@example.com',
    subject='Welcome!',
    html_content='<h1>Hello World</h1>',
)
```

## 🔧 Requirements

- Python 3.10+
- Django 4.2+
- Pillow (for image processing)
- requests (for URL validation)

## 💡 Best Practices

1. **Import from submodules**: Use specific imports for better code organization
   ```python
   from utils.validators import validate_phone_number
   from utils.formatters import format_currency
   ```

2. **Use Django validators in models**: Leverage Django's validation framework
   ```python
   from django.db import models
   from utils.validators import PhoneNumberValidator
   
   class User(models.Model):
       phone = models.CharField(validators=[PhoneNumberValidator()])
   ```

3. **Handle exceptions gracefully**: Catch and handle custom exceptions
   ```python
   from utils.exceptions import FileProcessingException
   
   try:
       result = handle_file_upload(file)
   except FileProcessingException as e:
       logger.error(f"Upload failed: {e.message}", extra=e.details)
   ```

4. **Use formatter classes for consistency**: Configure once, use many times
   ```python
   from utils.formatters import DateFormatter, CurrencyFormatter
   
   date_fmt = DateFormatter(format_type='long', timezone_name='America/New_York')
   currency_fmt = CurrencyFormatter(currency_code='EUR', symbol_position='after')
   ```

## 📝 Type Hints

All functions and classes include comprehensive type hints for better IDE support and type checking:

```python
def format_currency(
    amount: float | Decimal | int,
    currency_code: str = 'USD',
    locale: str = 'en_US',
    symbol_position: str = 'before',
    include_symbol: bool = True,
    decimal_places: int | None = None,
) -> str:
    ...
```

## 🧪 Testing

All utilities are production-ready and include proper error handling. Test your implementations:

```python
# Example test
from django.test import TestCase
from utils.validators import validate_phone_number
from django.core.exceptions import ValidationError

class ValidatorTests(TestCase):
    def test_valid_phone_number(self):
        # Should not raise exception
        validate_phone_number("+1-555-123-4567")
    
    def test_invalid_phone_number(self):
        with self.assertRaises(ValidationError):
            validate_phone_number("123")
```

## 📚 Documentation Style

All code follows:
- **Google Style Docstrings**: Comprehensive documentation
- **PEP 8**: Python style guide compliance
- **Type Hints**: Python 3.10+ type annotations
- **Django Conventions**: Django 4.2+ best practices

## 🤝 Contributing

When extending this package:
1. Follow existing code style and documentation patterns
2. Add comprehensive docstrings with examples
3. Include type hints for all functions and methods
4. Add appropriate exception handling
5. Write tests for new functionality

## 📄 License

This utils package is part of your Django project and follows your project's license.

---

**Total Lines of Code**: ~2,600 lines
**Python Version**: 3.10+
**Django Version**: 4.2+
**Status**: Production Ready ✅
