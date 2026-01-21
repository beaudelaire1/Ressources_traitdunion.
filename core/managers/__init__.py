"""Custom Django model managers.

This module provides custom managers for Django models including:
- SoftDeleteManager: Manager that excludes soft-deleted objects by default
"""

from .soft_delete_manager import SoftDeleteManager

__all__ = ["SoftDeleteManager"]
