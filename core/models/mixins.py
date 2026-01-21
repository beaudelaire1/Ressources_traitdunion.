"""Model mixins for common functionality.

This module provides mixins that can be combined with Django models
to add specific functionality without inheritance complexity.
"""

from django.db import models
from django.utils import timezone


class ActivatableMixin(models.Model):
    """Mixin that adds is_active field for activating/deactivating objects.
    
    Useful for temporarily disabling objects without deleting them.
    
    Attributes:
        is_active: Boolean indicating if the object is active.
    
    Example:
        class Campaign(ActivatableMixin, models.Model):
            name = models.CharField(max_length=100)
            
        campaign = Campaign.objects.create(name="Summer Sale", is_active=True)
        campaign.deactivate()
        
        # Filter active objects
        Campaign.objects.filter(is_active=True)
    """

    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Indicates if this object is active",
    )

    class Meta:
        abstract = True

    def activate(self) -> None:
        """Activate this object."""
        self.is_active = True
        self.save(update_fields=["is_active"])

    def deactivate(self) -> None:
        """Deactivate this object."""
        self.is_active = False
        self.save(update_fields=["is_active"])


class PublishableMixin(models.Model):
    """Mixin that adds publishing functionality with scheduled publishing.
    
    Allows objects to be published immediately or scheduled for future publication.
    
    Attributes:
        is_published: Boolean indicating if the object is published.
        published_at: DateTime when the object was/will be published.
    
    Example:
        class Article(PublishableMixin, models.Model):
            title = models.CharField(max_length=200)
            
        article = Article.objects.create(title="News")
        article.publish()  # Publish immediately
        
        # Schedule for future
        article.published_at = timezone.now() + timedelta(days=7)
        article.save()
        
        # Check if currently published
        if article.is_currently_published():
            print("Article is live")
    """

    is_published = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Indicates if this object is published",
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
        help_text="DateTime when the object was/will be published",
    )

    class Meta:
        abstract = True

    def publish(self) -> None:
        """Publish this object immediately."""
        self.is_published = True
        self.published_at = timezone.now()
        self.save(update_fields=["is_published", "published_at"])

    def unpublish(self) -> None:
        """Unpublish this object."""
        self.is_published = False
        self.save(update_fields=["is_published"])

    def is_currently_published(self) -> bool:
        """Check if the object is currently published.
        
        Returns:
            True if published and publication date has passed, False otherwise.
        """
        if not self.is_published:
            return False
        if self.published_at and self.published_at > timezone.now():
            return False
        return True


class OrderableMixin(models.Model):
    """Mixin that adds ordering functionality to models.
    
    Allows objects to have a custom sort order.
    
    Attributes:
        order: Integer field for custom ordering.
    
    Example:
        class MenuItem(OrderableMixin, models.Model):
            name = models.CharField(max_length=100)
            
            class Meta:
                ordering = ['order', 'name']
                
        # Items will be ordered by the order field
        MenuItem.objects.all()
    """

    order = models.IntegerField(
        default=0,
        db_index=True,
        help_text="Order in which this object should appear",
    )

    class Meta:
        abstract = True
        ordering = ["order"]


class SEOMixin(models.Model):
    """Mixin that adds SEO fields to models.
    
    Provides meta title, description, and keywords for search engine optimization.
    
    Attributes:
        meta_title: SEO title (overrides default title).
        meta_description: SEO description for search results.
        meta_keywords: Comma-separated keywords for SEO.
    
    Example:
        class Article(SEOMixin, models.Model):
            title = models.CharField(max_length=200)
            
        article = Article.objects.create(
            title="Django Tips",
            meta_title="10 Django Tips for Beginners",
            meta_description="Learn essential Django tips...",
        )
    """

    meta_title = models.CharField(
        max_length=255,
        blank=True,
        help_text="SEO title (if different from main title)",
    )
    meta_description = models.TextField(
        max_length=160,
        blank=True,
        help_text="SEO description for search engines (max 160 chars)",
    )
    meta_keywords = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated keywords for SEO",
    )

    class Meta:
        abstract = True

    def get_meta_title(self) -> str:
        """Get the SEO title, falling back to main title if not set.
        
        Returns:
            The meta_title if set, otherwise the object's title attribute.
        """
        return self.meta_title or getattr(self, "title", "")

    def get_meta_description(self) -> str:
        """Get the SEO description.
        
        Returns:
            The meta_description string.
        """
        return self.meta_description

    def get_meta_keywords_list(self) -> list[str]:
        """Get SEO keywords as a list.
        
        Returns:
            List of keywords split from comma-separated string.
        """
        if not self.meta_keywords:
            return []
        return [kw.strip() for kw in self.meta_keywords.split(",")]
