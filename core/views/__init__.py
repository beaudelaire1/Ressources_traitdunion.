"""Custom Django views for common patterns.

This module provides custom views including:
- HTMX-ready generic views
- Custom base views with enhanced functionality
"""

from .base_views import (
    EnhancedCreateView,
    EnhancedDeleteView,
    EnhancedListView,
    EnhancedUpdateView,
)
from .htmx_views import (
    HTMXCreateView,
    HTMXDeleteView,
    HTMXFormView,
    HTMXListView,
    HTMXUpdateView,
)

__all__ = [
    "HTMXListView",
    "HTMXCreateView",
    "HTMXUpdateView",
    "HTMXDeleteView",
    "HTMXFormView",
    "EnhancedListView",
    "EnhancedCreateView",
    "EnhancedUpdateView",
    "EnhancedDeleteView",
]
