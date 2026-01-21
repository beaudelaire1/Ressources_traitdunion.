"""Django abstract models and mixins.

This module provides reusable abstract models and mixins for common patterns:
- TimeStampedModel: Automatic created_at and updated_at timestamps
- SoftDeleteModel: Soft deletion with is_deleted flag
- SlugModel: Automatic slug generation from title
"""

from .base import SlugModel, SoftDeleteModel, TimeStampedModel
from .mixins import (
    ActivatableMixin,
    OrderableMixin,
    PublishableMixin,
    SEOMixin,
)

__all__ = [
    "TimeStampedModel",
    "SoftDeleteModel",
    "SlugModel",
    "ActivatableMixin",
    "OrderableMixin",
    "PublishableMixin",
    "SEOMixin",
]
