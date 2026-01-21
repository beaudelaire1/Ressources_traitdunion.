"""Cart models for e-commerce."""

from decimal import Decimal
from typing import Any

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from core.models.base import TimeStampedModel
from ecommerce.products.models import Product, ProductVariant


class Cart(TimeStampedModel):
    """Shopping cart model."""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="carts",
    )
    session_key = models.CharField(max_length=255, blank=True, db_index=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Cart"
        verbose_name_plural = "Carts"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["session_key"]),
        ]
    
    def __str__(self) -> str:
        return f"Cart {self.pk} - {self.user or self.session_key}"
    
    @property
    def total(self) -> Decimal:
        """Calculate cart total."""
        return sum(item.subtotal for item in self.items.all())
    
    @property
    def item_count(self) -> int:
        """Get total number of items."""
        return sum(item.quantity for item in self.items.all())
    
    def add_item(self, product: Product, quantity: int = 1, variant: ProductVariant | None = None) -> "CartItem":
        """Add item to cart."""
        item, created = self.items.get_or_create(
            product=product,
            variant=variant,
            defaults={"quantity": quantity, "price": product.price}
        )
        if not created:
            item.quantity += quantity
            item.save()
        return item
    
    def remove_item(self, product: Product, variant: ProductVariant | None = None) -> None:
        """Remove item from cart."""
        self.items.filter(product=product, variant=variant).delete()
    
    def clear(self) -> None:
        """Clear all items from cart."""
        self.items.all().delete()


class CartItem(TimeStampedModel):
    """Cart item model."""
    
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"
        unique_together = [["cart", "product", "variant"]]
    
    def __str__(self) -> str:
        return f"{self.product.title} x {self.quantity}"
    
    @property
    def subtotal(self) -> Decimal:
        """Calculate item subtotal."""
        return self.price * self.quantity
