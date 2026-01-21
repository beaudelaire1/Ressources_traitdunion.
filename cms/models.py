"""Core CMS models for pages, blocks, and menus.

This module provides the main CMS models for managing website content,
including pages, reusable content blocks, and navigation menus.
"""

from typing import Any

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models.base import TimeStampedModel, SlugModel, SoftDeleteModel
from core.models.mixins import PublishableMixin, OrderableMixin, SEOMixin


class Page(TimeStampedModel, SlugModel, PublishableMixin, SEOMixin, SoftDeleteModel):
    """Page model for CMS content.
    
    Represents a web page with content, metadata, and publishing controls.
    Supports hierarchical structure for nested pages.
    
    Attributes:
        title: Page title (inherited from SlugModel).
        slug: URL-friendly slug (inherited from SlugModel).
        content: Main page content (HTML allowed).
        excerpt: Short description/summary.
        parent: Parent page for hierarchical structure.
        template: Custom template name.
        author: User who created the page.
        is_published: Publication status (inherited from PublishableMixin).
        published_at: Publication date (inherited from PublishableMixin).
        is_homepage: Flag for homepage.
        allow_comments: Enable comments.
    
    Example:
        page = Page.objects.create(
            title="About Us",
            content="<p>We are a company...</p>",
            author=request.user,
        )
        page.publish()
    """
    
    content = models.TextField(
        blank=True,
        help_text="Main page content (HTML allowed)",
    )
    excerpt = models.TextField(
        max_length=500,
        blank=True,
        help_text="Short description or summary",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        help_text="Parent page for nested structure",
    )
    template = models.CharField(
        max_length=255,
        blank=True,
        default="cms/page_detail.html",
        help_text="Custom template for this page",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="pages",
        help_text="User who created this page",
    )
    is_homepage = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Set as homepage",
    )
    allow_comments = models.BooleanField(
        default=True,
        help_text="Allow comments on this page",
    )
    
    class Meta:
        verbose_name = "Page"
        verbose_name_plural = "Pages"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slug", "is_published"]),
            models.Index(fields=["parent", "is_published"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.title
    
    def get_absolute_url(self) -> str:
        """Get the URL for this page.
        
        Returns:
            URL string for the page detail view.
        """
        return reverse("cms:page_detail", kwargs={"slug": self.slug})
    
    def get_breadcrumbs(self) -> list["Page"]:
        """Get breadcrumb trail for this page.
        
        Returns:
            List of pages from root to current page.
        """
        breadcrumbs = [self]
        current = self.parent
        while current:
            breadcrumbs.insert(0, current)
            current = current.parent
        return breadcrumbs
    
    def get_children(self) -> models.QuerySet["Page"]:
        """Get published child pages.
        
        Returns:
            QuerySet of published child pages.
        """
        return self.children.filter(is_published=True, is_deleted=False)


class Block(TimeStampedModel, OrderableMixin):
    """Reusable content block.
    
    Content blocks can be attached to pages or used independently.
    Supports different block types for varied content.
    
    Attributes:
        title: Block title.
        content: Block content (HTML allowed).
        block_type: Type of block (text, html, image, video, etc.).
        page: Associated page (optional).
        identifier: Unique identifier for template access.
        is_active: Active status.
    
    Example:
        block = Block.objects.create(
            title="Testimonial",
            content="<p>Great service!</p>",
            block_type="testimonial",
            identifier="home_testimonial",
        )
    """
    
    BLOCK_TYPES = [
        ("text", "Text Block"),
        ("html", "HTML Block"),
        ("image", "Image Block"),
        ("video", "Video Block"),
        ("quote", "Quote Block"),
        ("testimonial", "Testimonial"),
        ("call_to_action", "Call to Action"),
        ("custom", "Custom"),
    ]
    
    title = models.CharField(
        max_length=255,
        help_text="Block title",
    )
    content = models.TextField(
        blank=True,
        help_text="Block content (HTML allowed)",
    )
    block_type = models.CharField(
        max_length=50,
        choices=BLOCK_TYPES,
        default="text",
        db_index=True,
        help_text="Type of content block",
    )
    page = models.ForeignKey(
        Page,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="blocks",
        help_text="Associated page (optional)",
    )
    identifier = models.SlugField(
        max_length=100,
        unique=True,
        blank=True,
        help_text="Unique identifier for template access",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Is this block active?",
    )
    
    class Meta:
        verbose_name = "Content Block"
        verbose_name_plural = "Content Blocks"
        ordering = ["order", "-created_at"]
        indexes = [
            models.Index(fields=["block_type", "is_active"]),
            models.Index(fields=["identifier"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.title} ({self.get_block_type_display()})"


class Menu(TimeStampedModel, OrderableMixin):
    """Navigation menu model.
    
    Represents a navigation menu with hierarchical structure.
    
    Attributes:
        name: Menu name.
        slug: URL-friendly identifier.
        location: Menu location identifier.
        is_active: Active status.
    
    Example:
        menu = Menu.objects.create(
            name="Main Navigation",
            slug="main-nav",
            location="header",
        )
    """
    
    name = models.CharField(
        max_length=100,
        help_text="Menu name",
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Unique identifier for template access",
    )
    location = models.CharField(
        max_length=50,
        default="header",
        db_index=True,
        help_text="Menu location (header, footer, sidebar, etc.)",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Is this menu active?",
    )
    
    class Meta:
        verbose_name = "Menu"
        verbose_name_plural = "Menus"
        ordering = ["order", "name"]
        indexes = [
            models.Index(fields=["location", "is_active"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.name


class MenuItem(TimeStampedModel, OrderableMixin):
    """Menu item model.
    
    Individual items within a menu, supporting nested structure.
    
    Attributes:
        menu: Parent menu.
        title: Item title.
        url: URL or path.
        page: Linked page (optional).
        parent: Parent menu item for nested structure.
        is_active: Active status.
        open_in_new_tab: Open link in new tab.
        css_class: Custom CSS class.
    
    Example:
        item = MenuItem.objects.create(
            menu=menu,
            title="Home",
            url="/",
            order=1,
        )
    """
    
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="Parent menu",
    )
    title = models.CharField(
        max_length=100,
        help_text="Menu item title",
    )
    url = models.CharField(
        max_length=255,
        blank=True,
        help_text="URL or path (leave blank if linking to a page)",
    )
    page = models.ForeignKey(
        Page,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="menu_items",
        help_text="Link to a page (alternative to URL)",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        help_text="Parent menu item for nested menus",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Is this menu item active?",
    )
    open_in_new_tab = models.BooleanField(
        default=False,
        help_text="Open link in new tab",
    )
    css_class = models.CharField(
        max_length=100,
        blank=True,
        help_text="Custom CSS class for styling",
    )
    
    class Meta:
        verbose_name = "Menu Item"
        verbose_name_plural = "Menu Items"
        ordering = ["order", "title"]
        indexes = [
            models.Index(fields=["menu", "is_active"]),
            models.Index(fields=["parent"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.menu.name} - {self.title}"
    
    def get_url(self) -> str:
        """Get the URL for this menu item.
        
        Returns:
            URL string, prioritizing page URL over custom URL.
        """
        if self.page:
            return self.page.get_absolute_url()
        return self.url or "#"
    
    def get_children(self) -> models.QuerySet["MenuItem"]:
        """Get active child menu items.
        
        Returns:
            QuerySet of active child items.
        """
        return self.children.filter(is_active=True).order_by("order")
