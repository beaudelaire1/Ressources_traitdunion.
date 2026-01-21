"""Product models for e-commerce.

This module provides models for managing products, categories, and variants.
"""

from decimal import Decimal
from typing import Any

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from core.models.base import TimeStampedModel, SlugModel, SoftDeleteModel
from core.models.mixins import PublishableMixin, SEOMixin, OrderableMixin


class Category(TimeStampedModel, SlugModel, PublishableMixin, SEOMixin):
    """Product category model.
    
    Hierarchical product categorization with SEO support.
    
    Attributes:
        title: Category name (inherited from SlugModel).
        slug: URL-friendly slug (inherited from SlugModel).
        description: Category description.
        parent: Parent category for hierarchy.
        image: Category image.
    
    Example:
        category = Category.objects.create(
            title="Electronics",
            description="Electronic devices and accessories",
        )
        category.publish()
    """
    
    description = models.TextField(
        blank=True,
        help_text="Category description",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        help_text="Parent category",
    )
    image = models.ImageField(
        upload_to="products/categories/",
        null=True,
        blank=True,
        help_text="Category image",
    )
    
    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["title"]
        indexes = [
            models.Index(fields=["slug", "is_published"]),
        ]
    
    def get_absolute_url(self) -> str:
        """Get URL for this category."""
        return reverse("ecommerce:category_detail", kwargs={"slug": self.slug})
    
    def get_products(self) -> models.QuerySet["Product"]:
        """Get published products in this category."""
        return self.products.filter(is_published=True, is_deleted=False)


class Product(TimeStampedModel, SlugModel, PublishableMixin, SEOMixin, SoftDeleteModel):
    """Product model.
    
    Main product model with pricing, inventory, and categorization.
    
    Attributes:
        title: Product name (inherited from SlugModel).
        slug: URL-friendly slug (inherited from SlugModel).
        description: Product description.
        short_description: Brief description.
        sku: Stock keeping unit.
        price: Product price.
        compare_price: Original price for discount display.
        cost_price: Cost price.
        category: Primary category.
        categories: Multiple categories.
        stock: Available quantity.
        low_stock_threshold: Alert threshold.
        weight: Product weight (kg).
        length: Length (cm).
        width: Width (cm).
        height: Height (cm).
        is_featured: Featured product flag.
        featured_order: Order for featured products.
    
    Example:
        product = Product.objects.create(
            title="Blue Widget",
            slug="blue-widget",
            description="A fantastic blue widget",
            price=Decimal("29.99"),
            stock=100,
            sku="BW-001",
        )
        product.publish()
    """
    
    description = models.TextField(
        blank=True,
        help_text="Detailed product description",
    )
    short_description = models.CharField(
        max_length=255,
        blank=True,
        help_text="Brief description for listings",
    )
    sku = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Stock Keeping Unit",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Selling price",
    )
    compare_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Original price for comparison",
    )
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Cost price",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        help_text="Primary category",
    )
    categories = models.ManyToManyField(
        Category,
        blank=True,
        related_name="additional_products",
        help_text="Additional categories",
    )
    stock = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Available quantity",
    )
    low_stock_threshold = models.IntegerField(
        default=10,
        help_text="Low stock alert threshold",
    )
    weight = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight in kg",
    )
    length = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Length in cm",
    )
    width = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Width in cm",
    )
    height = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Height in cm",
    )
    is_featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Featured product",
    )
    featured_order = models.IntegerField(
        default=0,
        help_text="Order for featured products",
    )
    
    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["slug", "is_published"]),
            models.Index(fields=["is_featured", "featured_order"]),
            models.Index(fields=["category", "is_published"]),
        ]
    
    def get_absolute_url(self) -> str:
        """Get URL for this product."""
        return reverse("ecommerce:product_detail", kwargs={"slug": self.slug})
    
    @property
    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        return self.stock > 0
    
    @property
    def is_low_stock(self) -> bool:
        """Check if stock is below threshold."""
        return 0 < self.stock <= self.low_stock_threshold
    
    @property
    def discount_percentage(self) -> int:
        """Calculate discount percentage."""
        if self.compare_price and self.compare_price > self.price:
            return int((1 - self.price / self.compare_price) * 100)
        return 0
    
    def decrease_stock(self, quantity: int) -> None:
        """Decrease stock by quantity."""
        self.stock = max(0, self.stock - quantity)
        self.save(update_fields=["stock"])
    
    def increase_stock(self, quantity: int) -> None:
        """Increase stock by quantity."""
        self.stock += quantity
        self.save(update_fields=["stock"])


class ProductImage(TimeStampedModel, OrderableMixin):
    """Product image model."""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
        help_text="Associated product",
    )
    image = models.ImageField(
        upload_to="products/images/",
        help_text="Product image",
    )
    alt_text = models.CharField(
        max_length=255,
        blank=True,
        help_text="Alternative text",
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Primary product image",
    )
    
    class Meta:
        verbose_name = "Product Image"
        verbose_name_plural = "Product Images"
        ordering = ["-is_primary", "order"]
    
    def __str__(self) -> str:
        return f"{self.product.title} - Image {self.order}"


class ProductVariant(TimeStampedModel):
    """Product variant model for size, color, etc."""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
        help_text="Parent product",
    )
    name = models.CharField(
        max_length=100,
        help_text="Variant name (e.g., 'Large Red')",
    )
    sku = models.CharField(
        max_length=100,
        unique=True,
        help_text="Variant SKU",
    )
    price_adjustment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Price adjustment from base product",
    )
    stock = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Variant stock",
    )
    attributes = models.JSONField(
        default=dict,
        blank=True,
        help_text="Variant attributes (JSON)",
    )
    
    class Meta:
        verbose_name = "Product Variant"
        verbose_name_plural = "Product Variants"
        ordering = ["product", "name"]
        unique_together = [["product", "name"]]
    
    def __str__(self) -> str:
        return f"{self.product.title} - {self.name}"
    
    @property
    def final_price(self) -> Decimal:
        """Calculate final price with adjustment."""
        return self.product.price + self.price_adjustment
