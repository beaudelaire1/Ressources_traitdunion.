"""Inventory management utilities."""

from typing import Any
from decimal import Decimal

from django.db import transaction
from django.db.models import F

from ecommerce.products.models import Product, ProductVariant


class InventoryManager:
    """Utility for managing product inventory."""
    
    @staticmethod
    @transaction.atomic
    def reserve_stock(product: Product, quantity: int, variant: ProductVariant | None = None) -> bool:
        """Reserve stock for an order.
        
        Args:
            product: Product instance.
            quantity: Quantity to reserve.
            variant: Optional product variant.
            
        Returns:
            True if successful, False if insufficient stock.
        """
        if variant:
            if variant.stock >= quantity:
                variant.stock = F("stock") - quantity
                variant.save(update_fields=["stock"])
                variant.refresh_from_db()
                return True
            return False
        else:
            if product.stock >= quantity:
                product.stock = F("stock") - quantity
                product.save(update_fields=["stock"])
                product.refresh_from_db()
                return True
            return False
    
    @staticmethod
    @transaction.atomic
    def release_stock(product: Product, quantity: int, variant: ProductVariant | None = None) -> None:
        """Release reserved stock."""
        if variant:
            variant.stock = F("stock") + quantity
            variant.save(update_fields=["stock"])
        else:
            product.stock = F("stock") + quantity
            product.save(update_fields=["stock"])
    
    @staticmethod
    def check_availability(product: Product, quantity: int, variant: ProductVariant | None = None) -> bool:
        """Check if product is available in requested quantity."""
        if variant:
            return variant.stock >= quantity
        return product.stock >= quantity
    
    @staticmethod
    def get_low_stock_products(threshold: int | None = None) -> list[Product]:
        """Get products with low stock."""
        products = Product.objects.filter(is_deleted=False)
        if threshold:
            products = products.filter(stock__lte=threshold, stock__gt=0)
        else:
            products = products.filter(stock__lte=F("low_stock_threshold"), stock__gt=0)
        return list(products)
