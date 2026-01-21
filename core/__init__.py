"""Core Django package with reusable models, views, mixins, and utilities.

This package provides a comprehensive set of Django utilities including:
- Abstract models with common patterns (timestamps, soft delete, slugs)
- HTMX-ready views and mixins
- AJAX form handling
- Custom managers and middleware
- Reusable decorators

Example:
    from core.models import TimeStampedModel, SoftDeleteModel
    from core.mixins import HTMXResponseMixin
    
    class Article(TimeStampedModel, SoftDeleteModel):
        title = models.CharField(max_length=200)
"""

__version__ = "1.0.0"
__all__ = [
    "models",
    "views",
    "mixins",
    "decorators",
    "middleware",
    "managers",
]
