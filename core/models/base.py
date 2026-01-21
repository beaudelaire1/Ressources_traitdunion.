"""Abstract base models for Django applications.

This module provides abstract models that implement common patterns:
- TimeStampedModel: Automatic timestamp tracking
- SoftDeleteModel: Soft deletion pattern
- SlugModel: Automatic slug generation
"""

from typing import Any

from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from core.managers.soft_delete_manager import SoftDeleteManager


class TimeStampedModel(models.Model):
    """Abstract model that adds automatic timestamp fields.
    
    This model automatically tracks creation and modification times.
    The timestamps are set automatically and should not be modified manually.
    
    Attributes:
        created_at: DateTime when the object was created (auto-set).
        updated_at: DateTime when the object was last updated (auto-updated).
    
    Example:
        class Article(TimeStampedModel):
            title = models.CharField(max_length=200)
            
        article = Article.objects.create(title="Example")
        print(article.created_at)  # Auto-populated
        article.title = "Updated"
        article.save()
        print(article.updated_at)  # Auto-updated
    """

    created_at = models.DateTimeField(
        auto_now_add=True,
        editable=False,
        db_index=True,
        help_text="DateTime when the object was created",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        editable=False,
        db_index=True,
        help_text="DateTime when the object was last updated",
    )

    class Meta:
        abstract = True
        ordering = ["-created_at"]
        get_latest_by = "created_at"

    def save(self, *args, **kwargs) -> None:
        """Save the model instance with automatic timestamp updates.
        
        Args:
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
        """
        if not self.pk:
            self.created_at = timezone.now()
        self.updated_at = timezone.now()
        super().save(*args, **kwargs)


class SoftDeleteModel(models.Model):
    """Abstract model that implements soft deletion pattern.
    
    Objects are marked as deleted rather than being removed from the database.
    This allows for data recovery and maintains referential integrity.
    
    Attributes:
        is_deleted: Boolean flag indicating if object is deleted.
        deleted_at: DateTime when the object was deleted (nullable).
    
    Example:
        class Article(SoftDeleteModel):
            title = models.CharField(max_length=200)
            objects = SoftDeleteManager()
            
        article = Article.objects.create(title="Example")
        article.delete()  # Soft delete
        
        # Won't appear in default queries
        Article.objects.all()  # Empty
        
        # Access deleted objects
        Article.all_objects.dead()  # Returns deleted article
        
        # Restore
        article.restore()
    """

    is_deleted = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Indicates if this object has been soft deleted",
    )
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        help_text="DateTime when the object was deleted",
    )

    objects = SoftDeleteManager()
    all_objects = SoftDeleteManager(include_deleted=True)

    class Meta:
        abstract = True

    def delete(self, using: Any = None, keep_parents: bool = False) -> tuple[int, dict[str, int]]:
        """Soft delete the object by setting is_deleted flag.
        
        Args:
            using: Database alias to use (default: None).
            keep_parents: Keep parent objects (default: False).
            
        Returns:
            Tuple of (number of objects marked as deleted, dict of models).
        """
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])
        return (1, {self._meta.label: 1})

    def hard_delete(self, using: Any = None, keep_parents: bool = False) -> tuple[int, dict[str, int]]:
        """Permanently delete the object from the database.
        
        Args:
            using: Database alias to use (default: None).
            keep_parents: Keep parent objects (default: False).
            
        Returns:
            Tuple of (number of objects deleted, dict of models).
        """
        return super().delete(using=using, keep_parents=keep_parents)

    def restore(self) -> None:
        """Restore a soft-deleted object.
        
        Clears the is_deleted flag and deleted_at timestamp.
        """
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at"])


class SlugModel(models.Model):
    """Abstract model that automatically generates slugs from a title field.
    
    Generates URL-friendly slugs from the title field. Handles uniqueness
    by appending numbers if necessary.
    
    Attributes:
        title: The title field used to generate the slug.
        slug: Auto-generated URL-friendly slug (unique).
    
    Example:
        class Article(SlugModel):
            # title and slug are inherited
            content = models.TextField()
            
        article = Article.objects.create(title="My Great Article")
        print(article.slug)  # "my-great-article"
        
        # Duplicate titles get numbered slugs
        article2 = Article.objects.create(title="My Great Article")
        print(article2.slug)  # "my-great-article-1"
    """

    title = models.CharField(
        max_length=255,
        help_text="Title of the object (used to generate slug)",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        db_index=True,
        blank=True,
        help_text="URL-friendly slug (auto-generated from title)",
    )

    class Meta:
        abstract = True

    def _generate_unique_slug(self) -> str:
        """Generate a unique slug for this object.
        
        Creates a slug from the title and ensures uniqueness by appending
        a number if necessary.
        
        Returns:
            A unique slug string.
        """
        base_slug = slugify(self.title)
        if not base_slug:
            base_slug = "untitled"
            
        slug = base_slug
        counter = 1
        
        # Get the queryset excluding current instance if updating
        queryset = self.__class__.objects.all()
        if self.pk:
            queryset = queryset.exclude(pk=self.pk)
        
        # Keep incrementing counter until we find a unique slug
        while queryset.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
            
        return slug

    def save(self, *args, **kwargs) -> None:
        """Save the model instance with automatic slug generation.
        
        Args:
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
        """
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        """Return string representation of the object.
        
        Returns:
            The title of the object.
        """
        return self.title
