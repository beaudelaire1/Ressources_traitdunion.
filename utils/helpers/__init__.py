"""Helpers module.

This module provides utility helper functions for string and file manipulation.
"""

from .file_helpers import (
    handle_file_upload,
    validate_uploaded_file,
    optimize_image,
    generate_unique_filename,
    get_file_extension,
    get_file_size_display,
    calculate_file_hash,
    FileUploadHandler,
)
from .string_helpers import (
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

__all__ = [
    # String helpers
    "truncate_text",
    "slugify_text",
    "strip_html",
    "pluralize",
    "capitalize_first",
    "camel_to_snake",
    "snake_to_camel",
    "extract_urls",
    "mask_sensitive_data",
    "generate_random_string",
    # File helpers
    "handle_file_upload",
    "validate_uploaded_file",
    "optimize_image",
    "generate_unique_filename",
    "get_file_extension",
    "get_file_size_display",
    "calculate_file_hash",
    "FileUploadHandler",
]
