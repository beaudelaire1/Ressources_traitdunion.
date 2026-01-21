"""Page models with versioning support.

This module provides page versioning for tracking changes and rollback.
"""

from typing import Any

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models.base import TimeStampedModel


class PageVersion(TimeStampedModel):
    """Version history for pages.
    
    Stores snapshots of page content for versioning and rollback functionality.
    
    Attributes:
        page: Associated page.
        title: Page title at this version.
        content: Page content at this version.
        version_number: Sequential version number.
        created_by: User who created this version.
        change_message: Description of changes.
        is_current: Whether this is the current version.
    
    Example:
        # Create version when saving page
        version = PageVersion.objects.create(
            page=page,
            title=page.title,
            content=page.content,
            version_number=page.versions.count() + 1,
            created_by=request.user,
            change_message="Updated content",
        )
        
        # Rollback to previous version
        previous = page.versions.order_by('-version_number')[1]
        page.title = previous.title
        page.content = previous.content
        page.save()
    """
    
    page = models.ForeignKey(
        "cms.Page",
        on_delete=models.CASCADE,
        related_name="versions",
        help_text="Associated page",
    )
    title = models.CharField(
        max_length=255,
        help_text="Page title at this version",
    )
    content = models.TextField(
        blank=True,
        help_text="Page content at this version",
    )
    excerpt = models.TextField(
        max_length=500,
        blank=True,
        help_text="Page excerpt at this version",
    )
    version_number = models.PositiveIntegerField(
        help_text="Sequential version number",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="page_versions",
        help_text="User who created this version",
    )
    change_message = models.TextField(
        blank=True,
        help_text="Description of changes in this version",
    )
    is_current = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this the current version?",
    )
    
    # Store SEO data in version
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(max_length=160, blank=True)
    meta_keywords = models.CharField(max_length=255, blank=True)
    
    class Meta:
        verbose_name = "Page Version"
        verbose_name_plural = "Page Versions"
        ordering = ["-version_number", "-created_at"]
        unique_together = [["page", "version_number"]]
        indexes = [
            models.Index(fields=["page", "-version_number"]),
            models.Index(fields=["page", "is_current"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.page.title} - v{self.version_number}"
    
    def restore(self) -> None:
        """Restore page to this version.
        
        Updates the page with content from this version and marks
        this version as current.
        """
        self.page.title = self.title
        self.page.content = self.content
        self.page.excerpt = self.excerpt
        self.page.meta_title = self.meta_title
        self.page.meta_description = self.meta_description
        self.page.meta_keywords = self.meta_keywords
        self.page.save()
        
        # Mark this as current version
        PageVersion.objects.filter(page=self.page).update(is_current=False)
        self.is_current = True
        self.save()
    
    @classmethod
    def create_version(
        cls,
        page: Any,
        user: Any = None,
        change_message: str = "",
    ) -> "PageVersion":
        """Create a new version from current page state.
        
        Args:
            page: Page instance to version.
            user: User creating the version.
            change_message: Description of changes.
            
        Returns:
            Created PageVersion instance.
        """
        # Mark all existing versions as not current
        PageVersion.objects.filter(page=page).update(is_current=False)
        
        # Get next version number
        last_version = page.versions.order_by("-version_number").first()
        version_number = (last_version.version_number + 1) if last_version else 1
        
        # Create new version
        return cls.objects.create(
            page=page,
            title=page.title,
            content=page.content,
            excerpt=page.excerpt,
            meta_title=page.meta_title,
            meta_description=page.meta_description,
            meta_keywords=page.meta_keywords,
            version_number=version_number,
            created_by=user,
            change_message=change_message,
            is_current=True,
        )


class DynamicField(TimeStampedModel):
    """Custom field definition for dynamic templates.
    
    Allows pages to have custom fields beyond the standard content field.
    
    Attributes:
        page: Associated page.
        field_name: Unique field identifier.
        field_type: Type of field (text, textarea, image, etc.).
        label: Human-readable label.
        value: Field value.
        order: Display order.
    
    Example:
        # Add custom fields to a page
        field = DynamicField.objects.create(
            page=page,
            field_name="hero_image",
            field_type="image",
            label="Hero Image",
            value="/media/hero.jpg",
        )
        
        # Access in template
        {{ page.dynamic_fields.get(field_name='hero_image').value }}
    """
    
    FIELD_TYPES = [
        ("text", "Text"),
        ("textarea", "Text Area"),
        ("rich_text", "Rich Text"),
        ("image", "Image"),
        ("file", "File"),
        ("url", "URL"),
        ("email", "Email"),
        ("number", "Number"),
        ("date", "Date"),
        ("boolean", "Boolean"),
        ("json", "JSON"),
    ]
    
    page = models.ForeignKey(
        "cms.Page",
        on_delete=models.CASCADE,
        related_name="dynamic_fields",
        help_text="Associated page",
    )
    field_name = models.SlugField(
        max_length=100,
        help_text="Unique field identifier (use underscores)",
    )
    field_type = models.CharField(
        max_length=20,
        choices=FIELD_TYPES,
        default="text",
        help_text="Type of field",
    )
    label = models.CharField(
        max_length=100,
        help_text="Human-readable label",
    )
    value = models.TextField(
        blank=True,
        help_text="Field value",
    )
    help_text = models.CharField(
        max_length=255,
        blank=True,
        help_text="Help text for this field",
    )
    is_required = models.BooleanField(
        default=False,
        help_text="Is this field required?",
    )
    order = models.IntegerField(
        default=0,
        help_text="Display order",
    )
    
    class Meta:
        verbose_name = "Dynamic Field"
        verbose_name_plural = "Dynamic Fields"
        ordering = ["order", "field_name"]
        unique_together = [["page", "field_name"]]
        indexes = [
            models.Index(fields=["page", "field_name"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.page.title} - {self.label}"
