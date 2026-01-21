"""Custom manager for handling soft-deleted objects.

This module provides a manager that automatically filters out soft-deleted
objects from querysets while providing access to all objects including deleted ones.
"""

from django.db import models
from django.db.models.query import QuerySet


class SoftDeleteQuerySet(QuerySet):
    """Custom QuerySet that provides soft delete functionality.
    
    This queryset adds methods for soft deleting and restoring objects,
    as well as filtering deleted/active objects.
    """

    def delete(self) -> tuple[int, dict[str, int]]:
        """Soft delete all objects in the queryset.
        
        Returns:
            A tuple of (number of objects marked as deleted, dict of models).
        """
        return self.update(is_deleted=True, deleted_at=models.functions.Now())

    def hard_delete(self) -> tuple[int, dict[str, int]]:
        """Permanently delete all objects in the queryset.
        
        Returns:
            A tuple of (number of objects deleted, dict of models).
        """
        return super().delete()

    def alive(self) -> QuerySet:
        """Return only non-deleted objects.
        
        Returns:
            QuerySet containing only objects where is_deleted=False.
        """
        return self.filter(is_deleted=False)

    def dead(self) -> QuerySet:
        """Return only deleted objects.
        
        Returns:
            QuerySet containing only objects where is_deleted=True.
        """
        return self.filter(is_deleted=True)

    def restore(self) -> int:
        """Restore soft-deleted objects in the queryset.
        
        Returns:
            Number of objects restored.
        """
        return self.update(is_deleted=False, deleted_at=None)


class SoftDeleteManager(models.Manager):
    """Manager that excludes soft-deleted objects by default.
    
    This manager automatically filters out objects marked as deleted,
    while providing access to all objects through the `all_objects` method.
    
    Attributes:
        _include_deleted: Flag to include deleted objects in queries.
    
    Example:
        class Article(SoftDeleteModel):
            title = models.CharField(max_length=200)
            objects = SoftDeleteManager()
        
        # Returns only non-deleted articles
        Article.objects.all()
        
        # Returns all articles including deleted
        Article.all_objects.all()
        
        # Soft delete
        article.delete()
        
        # Restore
        article.restore()
    """

    def __init__(self, *args, include_deleted: bool = False, **kwargs):
        """Initialize the manager.
        
        Args:
            include_deleted: If True, include deleted objects in default queries.
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
        """
        super().__init__(*args, **kwargs)
        self._include_deleted = include_deleted

    def get_queryset(self) -> SoftDeleteQuerySet:
        """Return the queryset for this manager.
        
        Returns:
            SoftDeleteQuerySet filtered by deletion status.
        """
        queryset = SoftDeleteQuerySet(self.model, using=self._db)
        if not self._include_deleted:
            return queryset.filter(is_deleted=False)
        return queryset

    def alive(self) -> QuerySet:
        """Return only non-deleted objects.
        
        Returns:
            QuerySet containing only active objects.
        """
        return self.get_queryset().alive()

    def dead(self) -> QuerySet:
        """Return only deleted objects.
        
        Returns:
            QuerySet containing only deleted objects.
        """
        return self.get_queryset().dead()

    def all_objects(self) -> QuerySet:
        """Return all objects including deleted ones.
        
        Returns:
            QuerySet containing all objects regardless of deletion status.
        """
        return SoftDeleteQuerySet(self.model, using=self._db)
