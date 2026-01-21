"""String manipulation helper functions.

This module provides utilities for common string operations including
truncation, slugification, HTML stripping, and case conversion.

Example:
    >>> from utils.helpers import truncate_text, slugify_text
    >>> 
    >>> truncate_text("This is a long text", max_length=10)
    'This is...'
    >>> slugify_text("Hello World!")
    'hello-world'
"""

import html
import random
import re
import string
import unicodedata
from typing import Pattern


def truncate_text(
    text: str,
    max_length: int = 100,
    suffix: str = '...',
    preserve_words: bool = True,
) -> str:
    """Truncate text to specified length.
    
    Args:
        text: Text to truncate.
        max_length: Maximum length (default: 100).
        suffix: Suffix to append when truncated (default: '...').
        preserve_words: Whether to avoid breaking words (default: True).
        
    Returns:
        Truncated text.
        
    Example:
        >>> truncate_text("This is a long text", max_length=10)
        'This is...'
        >>> truncate_text("Hello World", max_length=20)
        'Hello World'
    """
    if len(text) <= max_length:
        return text
    
    truncated_length = max_length - len(suffix)
    
    if preserve_words:
        # Find the last space within the truncated length
        truncated = text[:truncated_length].rsplit(' ', 1)[0]
    else:
        truncated = text[:truncated_length]
    
    return truncated + suffix


def slugify_text(
    text: str,
    max_length: int | None = None,
    separator: str = '-',
    lowercase: bool = True,
    allow_unicode: bool = False,
) -> str:
    """Convert text to URL-friendly slug.
    
    Args:
        text: Text to slugify.
        max_length: Maximum length of slug.
        separator: Separator character (default: '-').
        lowercase: Convert to lowercase (default: True).
        allow_unicode: Allow Unicode characters (default: False).
        
    Returns:
        Slugified text.
        
    Example:
        >>> slugify_text("Hello World!")
        'hello-world'
        >>> slugify_text("Café & Restaurant", allow_unicode=True)
        'café-restaurant'
    """
    # Normalize Unicode characters
    if allow_unicode:
        text = unicodedata.normalize('NFKC', text)
    else:
        # Convert to ASCII
        text = unicodedata.normalize('NFKD', text)
        text = text.encode('ascii', 'ignore').decode('ascii')
    
    # Convert to lowercase if requested
    if lowercase:
        text = text.lower()
    
    # Replace spaces and special characters with separator
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', separator, text)
    
    # Remove leading/trailing separators
    text = text.strip(separator)
    
    # Truncate if max_length specified
    if max_length:
        text = text[:max_length].rstrip(separator)
    
    return text


def strip_html(text: str, replace_with: str = ' ') -> str:
    """Remove HTML tags from text.
    
    Args:
        text: Text containing HTML.
        replace_with: String to replace tags with (default: ' ').
        
    Returns:
        Text without HTML tags.
        
    Example:
        >>> strip_html('<p>Hello <strong>World</strong>!</p>')
        'Hello World!'
        >>> strip_html('<div>Test</div><div>Text</div>')
        'Test Text'
    """
    # Unescape HTML entities first
    text = html.unescape(text)
    
    # Remove script and style elements
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', replace_with, text)
    
    # Clean up multiple spaces
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def pluralize(
    word: str,
    count: int = 2,
    plural_form: str | None = None,
) -> str:
    """Convert word to plural form.
    
    Args:
        word: Word to pluralize.
        count: Count to determine if plural (default: 2).
        plural_form: Custom plural form (optional).
        
    Returns:
        Singular or plural form based on count.
        
    Example:
        >>> pluralize('cat', 1)
        'cat'
        >>> pluralize('cat', 2)
        'cats'
        >>> pluralize('child', 2, 'children')
        'children'
    """
    if count == 1:
        return word
    
    if plural_form:
        return plural_form
    
    # Simple pluralization rules
    if word.endswith('y') and len(word) > 1 and word[-2] not in 'aeiou':
        return word[:-1] + 'ies'
    elif word.endswith(('s', 'x', 'z', 'ch', 'sh')):
        return word + 'es'
    elif word.endswith('f'):
        return word[:-1] + 'ves'
    elif word.endswith('fe'):
        return word[:-2] + 'ves'
    else:
        return word + 's'


def capitalize_first(text: str, preserve_rest: bool = True) -> str:
    """Capitalize first letter of text.
    
    Args:
        text: Text to capitalize.
        preserve_rest: Whether to preserve case of remaining text (default: True).
        
    Returns:
        Text with first letter capitalized.
        
    Example:
        >>> capitalize_first('hello world')
        'Hello world'
        >>> capitalize_first('HELLO', preserve_rest=False)
        'Hello'
    """
    if not text:
        return text
    
    if preserve_rest:
        return text[0].upper() + text[1:]
    else:
        return text[0].upper() + text[1:].lower()


def camel_to_snake(text: str) -> str:
    """Convert camelCase or PascalCase to snake_case.
    
    Args:
        text: Text in camelCase or PascalCase.
        
    Returns:
        Text in snake_case.
        
    Example:
        >>> camel_to_snake('camelCase')
        'camel_case'
        >>> camel_to_snake('PascalCase')
        'pascal_case'
        >>> camel_to_snake('HTTPSConnection')
        'https_connection'
    """
    # Insert underscore before uppercase letters
    text = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', text)
    text = re.sub('([a-z0-9])([A-Z])', r'\1_\2', text)
    
    return text.lower()


def snake_to_camel(text: str, capitalize_first: bool = False) -> str:
    """Convert snake_case to camelCase or PascalCase.
    
    Args:
        text: Text in snake_case.
        capitalize_first: Whether to capitalize first letter (PascalCase).
        
    Returns:
        Text in camelCase or PascalCase.
        
    Example:
        >>> snake_to_camel('snake_case')
        'snakeCase'
        >>> snake_to_camel('snake_case', capitalize_first=True)
        'SnakeCase'
    """
    components = text.split('_')
    
    if capitalize_first:
        return ''.join(x.capitalize() for x in components)
    else:
        return components[0] + ''.join(x.capitalize() for x in components[1:])


def extract_urls(text: str) -> list[str]:
    """Extract URLs from text.
    
    Args:
        text: Text containing URLs.
        
    Returns:
        List of URLs found in text.
        
    Example:
        >>> extract_urls('Visit https://example.com and http://test.com')
        ['https://example.com', 'http://test.com']
    """
    # URL pattern
    url_pattern = re.compile(
        r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    )
    
    return url_pattern.findall(text)


def mask_sensitive_data(
    text: str,
    mask_char: str = '*',
    visible_chars: int = 4,
    mask_type: str = 'email',
) -> str:
    """Mask sensitive data like emails, phone numbers, credit cards.
    
    Args:
        text: Text containing sensitive data.
        mask_char: Character to use for masking (default: '*').
        visible_chars: Number of characters to keep visible (default: 4).
        mask_type: Type of data to mask ('email', 'phone', 'credit_card', 'generic').
        
    Returns:
        Masked text.
        
    Example:
        >>> mask_sensitive_data('john.doe@example.com', mask_type='email')
        'j***@example.com'
        >>> mask_sensitive_data('1234567890', mask_type='phone')
        '******7890'
        >>> mask_sensitive_data('4532015112830366', mask_type='credit_card')
        '************0366'
    """
    if not text:
        return text
    
    if mask_type == 'email':
        # Mask email: j***@example.com
        if '@' in text:
            local, domain = text.split('@', 1)
            if len(local) > 1:
                masked_local = local[0] + mask_char * (len(local) - 1)
                return f"{masked_local}@{domain}"
        return text
    
    elif mask_type == 'credit_card':
        # Mask credit card: ************1234
        cleaned = re.sub(r'[\s-]', '', text)
        if len(cleaned) >= visible_chars:
            masked = mask_char * (len(cleaned) - visible_chars) + cleaned[-visible_chars:]
            return masked
        return text
    
    elif mask_type == 'phone':
        # Mask phone: ******1234
        cleaned = re.sub(r'[\s\-\(\)\.]', '', text)
        if len(cleaned) >= visible_chars:
            masked = mask_char * (len(cleaned) - visible_chars) + cleaned[-visible_chars:]
            return masked
        return text
    
    else:  # generic
        # Mask generic: keep first and last N chars visible
        if len(text) > visible_chars * 2:
            return (
                text[:visible_chars]
                + mask_char * (len(text) - visible_chars * 2)
                + text[-visible_chars:]
            )
        return mask_char * len(text)


def generate_random_string(
    length: int = 16,
    include_uppercase: bool = True,
    include_lowercase: bool = True,
    include_digits: bool = True,
    include_special: bool = False,
    custom_chars: str | None = None,
) -> str:
    """Generate a random string.
    
    Args:
        length: Length of string to generate (default: 16).
        include_uppercase: Include uppercase letters (default: True).
        include_lowercase: Include lowercase letters (default: True).
        include_digits: Include digits (default: True).
        include_special: Include special characters (default: False).
        custom_chars: Custom character set to use (overrides other options).
        
    Returns:
        Random string.
        
    Example:
        >>> len(generate_random_string(32))
        32
        >>> generate_random_string(8, include_digits=False, include_lowercase=False)
        'ABCDEFGH'  # Example output
    """
    if custom_chars:
        chars = custom_chars
    else:
        chars = ''
        if include_uppercase:
            chars += string.ascii_uppercase
        if include_lowercase:
            chars += string.ascii_lowercase
        if include_digits:
            chars += string.digits
        if include_special:
            chars += string.punctuation
        
        if not chars:
            chars = string.ascii_letters + string.digits
    
    return ''.join(random.choice(chars) for _ in range(length))
