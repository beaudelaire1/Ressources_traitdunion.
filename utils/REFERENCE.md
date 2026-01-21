# Utils Package - Quick Reference

## Import Statements

```python
# Validators
from utils.validators import (
    validate_phone_number,
    validate_credit_card,
    validate_postal_code,
    validate_file_size,
    validate_file_extension,
    validate_image_dimensions,
    validate_url_accessible,
    validate_strong_password,
    validate_age_range,
    validate_json_structure,
    PhoneNumberValidator,
    CreditCardValidator,
    FileSizeValidator,
    FileExtensionValidator,
    ImageDimensionsValidator,
    StrongPasswordValidator,
)

# Date Formatters
from utils.formatters import (
    format_date,
    format_datetime,
    format_time,
    format_relative_time,
    format_time_ago,
    parse_date,
    DateFormatter,
)

# Currency Formatters
from utils.formatters import (
    format_currency,
    parse_currency,
    convert_currency,
    get_currency_symbol,
    CurrencyFormatter,
)

# String Helpers
from utils.helpers import (
    truncate_text,
    slugify_text,
    strip_html,
    pluralize,
    capitalize_first,
    camel_to_snake,
    snake_to_camel,
    extract_urls,
    mask_sensitive_data,
    generate_random_string,
)

# File Helpers
from utils.helpers import (
    handle_file_upload,
    validate_uploaded_file,
    optimize_image,
    generate_unique_filename,
    get_file_extension,
    get_file_size_display,
    calculate_file_hash,
    FileUploadHandler,
)

# Exceptions
from utils.exceptions import (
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
```

## Function Signatures

### Validators

```python
validate_phone_number(value: str) -> None
validate_credit_card(value: str) -> None
validate_postal_code(value: str, country: str = 'US') -> None
validate_file_size(file: UploadedFile, max_size_mb: float = 5.0) -> None
validate_file_extension(file: UploadedFile, allowed_extensions: list[str] | None = None) -> None
validate_image_dimensions(file: UploadedFile, min_width: int | None = None, min_height: int | None = None, max_width: int | None = None, max_height: int | None = None) -> None
validate_url_accessible(url: str, timeout: int = 5) -> None
validate_strong_password(password: str) -> None
validate_age_range(birth_date: date, min_age: int | None = None, max_age: int | None = None) -> None
validate_json_structure(value: str, required_keys: list[str] | None = None) -> None
```

### Date Formatters

```python
format_date(value: date | datetime, format_type: DateFormatType = 'medium', locale: str = 'en') -> str
format_datetime(value: datetime, format_type: DateFormatType = 'medium', time_format: TimeFormatType = 'short', timezone_name: str | None = None, locale: str = 'en') -> str
format_time(value: time | datetime, format_type: TimeFormatType = 'short') -> str
format_relative_time(value: datetime, reference: datetime | None = None, locale: str = 'en') -> str
format_time_ago(value: datetime, locale: str = 'en') -> str
parse_date(value: str, format_string: str | None = None) -> date
```

### Currency Formatters

```python
format_currency(amount: float | Decimal | int, currency_code: str = 'USD', locale: str = 'en_US', symbol_position: str = 'before', include_symbol: bool = True, decimal_places: int | None = None) -> str
parse_currency(value: str, currency_code: str | None = None) -> Decimal
convert_currency(amount: float | Decimal, from_currency: str, to_currency: str, exchange_rates: dict[str, float] | None = None) -> Decimal
get_currency_symbol(currency_code: str) -> str
```

### String Helpers

```python
truncate_text(text: str, max_length: int = 100, suffix: str = '...', preserve_words: bool = True) -> str
slugify_text(text: str, max_length: int | None = None, separator: str = '-', lowercase: bool = True, allow_unicode: bool = False) -> str
strip_html(text: str, replace_with: str = ' ') -> str
pluralize(word: str, count: int = 2, plural_form: str | None = None) -> str
capitalize_first(text: str, preserve_rest: bool = True) -> str
camel_to_snake(text: str) -> str
snake_to_camel(text: str, capitalize_first: bool = False) -> str
extract_urls(text: str) -> list[str]
mask_sensitive_data(text: str, mask_char: str = '*', visible_chars: int = 4, mask_type: str = 'email') -> str
generate_random_string(length: int = 16, include_uppercase: bool = True, include_lowercase: bool = True, include_digits: bool = True, include_special: bool = False, custom_chars: str | None = None) -> str
```

### File Helpers

```python
generate_unique_filename(original_filename: str, prefix: str = '', suffix: str = '', use_uuid: bool = True) -> str
get_file_extension(filename: str) -> str
get_file_size_display(size_bytes: int) -> str
calculate_file_hash(file: UploadedFile, algorithm: str = 'sha256') -> str
validate_uploaded_file(file: UploadedFile, allowed_extensions: list[str] | None = None, max_size_mb: float = 5.0, min_size_bytes: int = 0) -> dict[str, Any]
handle_file_upload(file: UploadedFile, upload_path: str = 'uploads/', allowed_extensions: list[str] | None = None, max_size_mb: float = 5.0, generate_unique_name: bool = True, optimize_images: bool = True) -> dict[str, Any]
optimize_image(file: UploadedFile, max_width: int = 1920, max_height: int = 1080, quality: int = 85, format: str | None = None) -> UploadedFile
```

## Quick Examples

```python
# Validate phone
validate_phone_number("+1-555-123-4567")

# Format currency
format_currency(1234.56, 'USD')  # "$1,234.56"

# Slugify text
slugify_text("Hello World!")  # "hello-world"

# Truncate text
truncate_text("Long text...", max_length=10)  # "Long te..."

# Format date
format_date(datetime.now(), 'long')  # "January 15, 2024"

# Time ago
format_time_ago(past_datetime)  # "2 hours ago"

# Mask email
mask_sensitive_data('john@example.com', mask_type='email')  # "j***@example.com"

# File upload
result = handle_file_upload(file, upload_path='docs/', max_size_mb=10)

# Raise exception
raise ValidationException("Invalid data", details={'field': 'email'})
```

## Django Model Usage

```python
from django.db import models
from utils.validators import PhoneNumberValidator, FileSizeValidator

class Profile(models.Model):
    phone = models.CharField(max_length=20, validators=[PhoneNumberValidator()])
    avatar = models.ImageField(validators=[FileSizeValidator(max_size_mb=2)])
```

## Django View Usage

```python
from django.shortcuts import render
from utils.formatters import format_currency, format_time_ago
from utils.helpers import slugify_text

def product_view(request, product_id):
    product = Product.objects.get(id=product_id)
    context = {
        'price': format_currency(product.price, 'USD'),
        'created': format_time_ago(product.created_at),
        'slug': slugify_text(product.name),
    }
    return render(request, 'product.html', context)
```

## Error Handling

```python
from utils.exceptions import ValidationException, FileProcessingException

try:
    validate_phone_number(phone)
except ValidationException as e:
    logger.error(f"Validation failed: {e.message}", extra=e.details)
    return JsonResponse(e.to_dict(), status=400)
```
