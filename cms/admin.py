"""Django admin configuration for CMS models.

This module configures the Django admin interface for CMS models.
"""

from typing import Any

from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html

from cms.models import Page, Block, Menu, MenuItem


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    """Admin interface for Page model.
    
    Provides comprehensive page management with publishing controls,
    hierarchy display, and SEO fields.
    """
    
    list_display = [
        "title",
        "slug",
        "author",
        "status_badge",
        "is_homepage",
        "created_at",
        "updated_at",
    ]
    list_filter = [
        "is_published",
        "is_homepage",
        "is_deleted",
        "created_at",
        "published_at",
    ]
    search_fields = ["title", "slug", "content", "meta_title"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["created_at", "updated_at", "deleted_at"]
    date_hierarchy = "created_at"
    
    fieldsets = (
        ("Basic Information", {
            "fields": ("title", "slug", "author", "parent"),
        }),
        ("Content", {
            "fields": ("content", "excerpt", "template"),
        }),
        ("Publishing", {
            "fields": ("is_published", "published_at", "is_homepage", "allow_comments"),
        }),
        ("SEO", {
            "fields": ("meta_title", "meta_description", "meta_keywords"),
            "classes": ("collapse",),
        }),
        ("Metadata", {
            "fields": ("created_at", "updated_at", "is_deleted", "deleted_at"),
            "classes": ("collapse",),
        }),
    )
    
    actions = ["publish_pages", "unpublish_pages", "make_homepage"]
    
    def status_badge(self, obj: Page) -> str:
        """Display status badge with color.
        
        Args:
            obj: Page instance.
            
        Returns:
            HTML string with colored badge.
        """
        if obj.is_deleted:
            return format_html('<span style="color: #999;">🗑️ Deleted</span>')
        if obj.is_published:
            return format_html('<span style="color: green;">✓ Published</span>')
        return format_html('<span style="color: orange;">○ Draft</span>')
    
    status_badge.short_description = "Status"
    
    def get_queryset(self, request: HttpRequest) -> QuerySet[Page]:
        """Get pages with related data.
        
        Args:
            request: HTTP request object.
            
        Returns:
            QuerySet with optimized queries.
        """
        return super().get_queryset(request).select_related("author", "parent")
    
    @admin.action(description="Publish selected pages")
    def publish_pages(self, request: HttpRequest, queryset: QuerySet[Page]) -> None:
        """Publish selected pages.
        
        Args:
            request: HTTP request object.
            queryset: Selected pages queryset.
        """
        for page in queryset:
            page.publish()
        self.message_user(request, f"{queryset.count()} pages published.")
    
    @admin.action(description="Unpublish selected pages")
    def unpublish_pages(self, request: HttpRequest, queryset: QuerySet[Page]) -> None:
        """Unpublish selected pages.
        
        Args:
            request: HTTP request object.
            queryset: Selected pages queryset.
        """
        for page in queryset:
            page.unpublish()
        self.message_user(request, f"{queryset.count()} pages unpublished.")
    
    @admin.action(description="Set as homepage")
    def make_homepage(self, request: HttpRequest, queryset: QuerySet[Page]) -> None:
        """Set first selected page as homepage.
        
        Args:
            request: HTTP request object.
            queryset: Selected pages queryset.
        """
        Page.objects.filter(is_homepage=True).update(is_homepage=False)
        page = queryset.first()
        if page:
            page.is_homepage = True
            page.save()
            self.message_user(request, f"'{page.title}' is now the homepage.")


class BlockInline(admin.TabularInline):
    """Inline admin for blocks on page edit form."""
    
    model = Block
    extra = 1
    fields = ["title", "block_type", "order", "is_active"]


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    """Admin interface for Block model.
    
    Manages reusable content blocks with type filtering.
    """
    
    list_display = [
        "title",
        "block_type",
        "page",
        "identifier",
        "is_active",
        "order",
        "created_at",
    ]
    list_filter = ["block_type", "is_active", "created_at"]
    search_fields = ["title", "content", "identifier"]
    list_editable = ["order", "is_active"]
    readonly_fields = ["created_at", "updated_at"]
    
    fieldsets = (
        ("Basic Information", {
            "fields": ("title", "block_type", "identifier", "page"),
        }),
        ("Content", {
            "fields": ("content",),
        }),
        ("Display", {
            "fields": ("order", "is_active"),
        }),
        ("Metadata", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )


class MenuItemInline(admin.TabularInline):
    """Inline admin for menu items on menu edit form."""
    
    model = MenuItem
    extra = 1
    fields = ["title", "url", "page", "parent", "order", "is_active"]


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    """Admin interface for Menu model.
    
    Manages navigation menus with inline menu items.
    """
    
    list_display = ["name", "slug", "location", "is_active", "item_count", "order"]
    list_filter = ["location", "is_active"]
    search_fields = ["name", "slug"]
    list_editable = ["order", "is_active"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["created_at", "updated_at"]
    inlines = [MenuItemInline]
    
    def item_count(self, obj: Menu) -> int:
        """Display number of menu items.
        
        Args:
            obj: Menu instance.
            
        Returns:
            Number of active menu items.
        """
        return obj.items.filter(is_active=True).count()
    
    item_count.short_description = "Items"


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    """Admin interface for MenuItem model.
    
    Manages individual menu items with hierarchical display.
    """
    
    list_display = [
        "title",
        "menu",
        "parent",
        "url_display",
        "is_active",
        "order",
        "open_in_new_tab",
    ]
    list_filter = ["menu", "is_active", "open_in_new_tab"]
    search_fields = ["title", "url"]
    list_editable = ["order", "is_active"]
    readonly_fields = ["created_at", "updated_at"]
    
    fieldsets = (
        ("Basic Information", {
            "fields": ("menu", "title", "parent"),
        }),
        ("Link", {
            "fields": ("url", "page", "open_in_new_tab"),
        }),
        ("Display", {
            "fields": ("order", "is_active", "css_class"),
        }),
        ("Metadata", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
    
    def url_display(self, obj: MenuItem) -> str:
        """Display the actual URL that will be used.
        
        Args:
            obj: MenuItem instance.
            
        Returns:
            URL string.
        """
        return obj.get_url()
    
    url_display.short_description = "URL"
    
    def get_queryset(self, request: HttpRequest) -> QuerySet[MenuItem]:
        """Get menu items with related data.
        
        Args:
            request: HTTP request object.
            
        Returns:
            QuerySet with optimized queries.
        """
        return super().get_queryset(request).select_related("menu", "page", "parent")
