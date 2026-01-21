"""Admin configuration for products."""

from django.contrib import admin
from ecommerce.products.models import Category, Product, ProductImage, ProductVariant


class ProductImageInline(admin.TabularInline):
    """Inline for product images."""
    model = ProductImage
    extra = 1


class ProductVariantInline(admin.TabularInline):
    """Inline for product variants."""
    model = ProductVariant
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for categories."""
    list_display = ["title", "slug", "parent", "is_published"]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for products."""
    list_display = ["title", "sku", "price", "stock", "is_published", "is_featured"]
    list_filter = ["is_published", "is_featured", "category"]
    search_fields = ["title", "sku"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductImageInline, ProductVariantInline]
