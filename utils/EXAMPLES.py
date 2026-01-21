"""Example usage of the utils package.

This file demonstrates how to use various utilities in the utils package.
"""

# ============================================================================
# VALIDATORS EXAMPLES
# ============================================================================

from utils.validators import (
    validate_phone_number,
    validate_credit_card,
    validate_strong_password,
    validate_file_size,
    PhoneNumberValidator,
)
from django.core.exceptions import ValidationError


def example_validators():
    """Example usage of validators."""
    print("=== Validators Examples ===\n")
    
    # Phone number validation
    try:
        validate_phone_number("+1-555-123-4567")
        print("✓ Phone number is valid")
    except ValidationError as e:
        print(f"✗ Phone validation failed: {e}")
    
    # Credit card validation
    try:
        validate_credit_card("4532015112830366")  # Valid Visa test card
        print("✓ Credit card is valid")
    except ValidationError as e:
        print(f"✗ Credit card validation failed: {e}")
    
    # Password strength validation
    try:
        validate_strong_password("MyP@ssw0rd")
        print("✓ Password is strong")
    except ValidationError as e:
        print(f"✗ Password validation failed: {e}")
    
    print()


# ============================================================================
# DATE FORMATTERS EXAMPLES
# ============================================================================

from utils.formatters import (
    format_date,
    format_datetime,
    format_relative_time,
    format_time_ago,
    DateFormatter,
)
from datetime import datetime, timedelta


def example_date_formatters():
    """Example usage of date formatters."""
    print("=== Date Formatters Examples ===\n")
    
    now = datetime.now()
    
    # Different date formats
    print(f"Short:  {format_date(now, 'short')}")
    print(f"Medium: {format_date(now, 'medium')}")
    print(f"Long:   {format_date(now, 'long')}")
    print(f"Full:   {format_date(now, 'full')}")
    print(f"ISO:    {format_date(now, 'iso')}")
    print()
    
    # Relative time
    past = now - timedelta(hours=2, minutes=30)
    future = now + timedelta(days=3)
    
    print(f"Past:   {format_relative_time(past)}")
    print(f"Future: {format_relative_time(future)}")
    print(f"Ago:    {format_time_ago(past)}")
    print()
    
    # Using DateFormatter class
    formatter = DateFormatter(format_type='long')
    print(f"Formatted: {formatter.format_date(now)}")
    print()


# ============================================================================
# CURRENCY FORMATTERS EXAMPLES
# ============================================================================

from utils.formatters import (
    format_currency,
    parse_currency,
    get_currency_symbol,
    CurrencyFormatter,
)


def example_currency_formatters():
    """Example usage of currency formatters."""
    print("=== Currency Formatters Examples ===\n")
    
    amount = 1234.56
    
    # Format different currencies
    print(f"USD: {format_currency(amount, 'USD')}")
    print(f"EUR: {format_currency(amount, 'EUR', symbol_position='after')}")
    print(f"GBP: {format_currency(amount, 'GBP')}")
    print(f"JPY: {format_currency(1234, 'JPY')}")  # No decimals
    print()
    
    # Get currency symbols
    print(f"USD symbol: {get_currency_symbol('USD')}")
    print(f"EUR symbol: {get_currency_symbol('EUR')}")
    print(f"GBP symbol: {get_currency_symbol('GBP')}")
    print()
    
    # Parse currency
    parsed = parse_currency('$1,234.56')
    print(f"Parsed: {parsed}")
    print()
    
    # Using CurrencyFormatter class
    formatter = CurrencyFormatter(currency_code='EUR', symbol_position='after')
    print(f"Formatted: {formatter.format(amount)}")
    print()


# ============================================================================
# STRING HELPERS EXAMPLES
# ============================================================================

from utils.helpers import (
    truncate_text,
    slugify_text,
    strip_html,
    pluralize,
    camel_to_snake,
    snake_to_camel,
    mask_sensitive_data,
)


def example_string_helpers():
    """Example usage of string helpers."""
    print("=== String Helpers Examples ===\n")
    
    # Truncate text
    long_text = "This is a very long text that needs to be truncated"
    print(f"Original:  {long_text}")
    print(f"Truncated: {truncate_text(long_text, max_length=30)}")
    print()
    
    # Slugify
    text = "Hello World! This is a Test 123"
    print(f"Original: {text}")
    print(f"Slug:     {slugify_text(text)}")
    print()
    
    # Strip HTML
    html = '<p>Hello <strong>World</strong>! <script>alert("XSS")</script></p>'
    print(f"HTML:     {html}")
    print(f"Stripped: {strip_html(html)}")
    print()
    
    # Pluralize
    print(f"1 cat:  {pluralize('cat', 1)}")
    print(f"2 cats: {pluralize('cat', 2)}")
    print(f"2 children: {pluralize('child', 2, 'children')}")
    print()
    
    # Case conversion
    print(f"camelCase → {camel_to_snake('camelCase')}")
    print(f"snake_case → {snake_to_camel('snake_case')}")
    print()
    
    # Mask sensitive data
    print(f"Email:       {mask_sensitive_data('john.doe@example.com', mask_type='email')}")
    print(f"Phone:       {mask_sensitive_data('1234567890', mask_type='phone')}")
    print(f"Credit Card: {mask_sensitive_data('4532015112830366', mask_type='credit_card')}")
    print()


# ============================================================================
# FILE HELPERS EXAMPLES
# ============================================================================

from utils.helpers import (
    generate_unique_filename,
    get_file_extension,
    get_file_size_display,
)


def example_file_helpers():
    """Example usage of file helpers."""
    print("=== File Helpers Examples ===\n")
    
    # Generate unique filename
    original = "photo.jpg"
    unique = generate_unique_filename(original, prefix='user_')
    print(f"Original: {original}")
    print(f"Unique:   {unique}")
    print()
    
    # Get file extension
    print(f"Extension of 'document.PDF': {get_file_extension('document.PDF')}")
    print()
    
    # File size display
    sizes = [1024, 1048576, 1073741824]
    for size in sizes:
        print(f"{size} bytes = {get_file_size_display(size)}")
    print()


# ============================================================================
# CUSTOM EXCEPTIONS EXAMPLES
# ============================================================================

from utils.exceptions import (
    ValidationException,
    FileProcessingException,
    ResourceNotFoundException,
)


def example_exceptions():
    """Example usage of custom exceptions."""
    print("=== Custom Exceptions Examples ===\n")
    
    # Raise ValidationException
    try:
        raise ValidationException(
            "Invalid email format",
            details={'field': 'email', 'value': 'invalid-email'}
        )
    except ValidationException as e:
        print(f"ValidationException caught:")
        print(f"  Message: {e.message}")
        print(f"  Code:    {e.code}")
        print(f"  Details: {e.details}")
        print(f"  Dict:    {e.to_dict()}")
        print()
    
    # Raise FileProcessingException
    try:
        raise FileProcessingException(
            "File size exceeds limit",
            details={'max_size': '5MB', 'actual_size': '10MB'}
        )
    except FileProcessingException as e:
        print(f"FileProcessingException caught:")
        print(f"  Message: {e.message}")
        print()
    
    # Raise ResourceNotFoundException
    try:
        raise ResourceNotFoundException(
            "User not found",
            details={'user_id': 12345}
        )
    except ResourceNotFoundException as e:
        print(f"ResourceNotFoundException caught:")
        print(f"  Message: {e.message}")
        print()


# ============================================================================
# DJANGO MODEL EXAMPLES
# ============================================================================

def example_django_usage():
    """Example of using utils in Django models."""
    print("=== Django Model Usage Examples ===\n")
    
    print("""
# Example Django Model using validators:

from django.db import models
from utils.validators import (
    PhoneNumberValidator,
    FileSizeValidator,
    FileExtensionValidator,
)

class UserProfile(models.Model):
    phone = models.CharField(
        max_length=20,
        validators=[PhoneNumberValidator()]
    )
    
    avatar = models.ImageField(
        upload_to='avatars/',
        validators=[
            FileSizeValidator(max_size_mb=2),
            FileExtensionValidator(['jpg', 'png', 'webp'])
        ]
    )

# Example Django Form using validators:

from django import forms
from utils.validators import validate_strong_password

class RegistrationForm(forms.Form):
    password = forms.CharField(
        widget=forms.PasswordInput,
        validators=[validate_strong_password]
    )

# Example Django View using formatters:

from django.shortcuts import render
from utils.formatters import format_currency, format_time_ago

def product_view(request, product_id):
    product = Product.objects.get(id=product_id)
    
    context = {
        'product': product,
        'price': format_currency(product.price, 'USD'),
        'created': format_time_ago(product.created_at),
    }
    
    return render(request, 'product.html', context)

# Example Django Template using helpers:

{% load static %}
{{ product.description|truncate_text:100 }}
{{ product.name|slugify_text }}
    """)
    print()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print("UTILS PACKAGE - COMPREHENSIVE EXAMPLES")
    print("=" * 70 + "\n")
    
    example_validators()
    example_date_formatters()
    example_currency_formatters()
    example_string_helpers()
    example_file_helpers()
    example_exceptions()
    example_django_usage()
    
    print("=" * 70)
    print("All examples completed successfully!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
