"""Shipping models."""

from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models

from core.models.base import TimeStampedModel
from core.models.mixins import ActivatableMixin


class ShippingZone(TimeStampedModel, ActivatableMixin):
    """Shipping zone model."""
    
    name = models.CharField(max_length=100, help_text="Zone name")
    countries = models.TextField(help_text="Comma-separated country codes")
    
    class Meta:
        verbose_name = "Shipping Zone"
        verbose_name_plural = "Shipping Zones"
        ordering = ["name"]
    
    def __str__(self) -> str:
        return self.name


class ShippingMethod(TimeStampedModel, ActivatableMixin):
    """Shipping method model."""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    zone = models.ForeignKey(ShippingZone, on_delete=models.CASCADE, related_name="methods")
    base_cost = models.DecimalField(
        max_digits=10, decimal_places=2, 
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    cost_per_kg = models.DecimalField(
        max_digits=10, decimal_places=2, 
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    min_order_value = models.DecimalField(
        max_digits=10, decimal_places=2, 
        default=Decimal("0.00"),
        help_text="Minimum order value for this method"
    )
    max_order_value = models.DecimalField(
        max_digits=10, decimal_places=2, 
        null=True, blank=True,
        help_text="Maximum order value for this method"
    )
    estimated_days = models.IntegerField(help_text="Estimated delivery days")
    
    class Meta:
        verbose_name = "Shipping Method"
        verbose_name_plural = "Shipping Methods"
        ordering = ["zone", "base_cost"]
    
    def __str__(self) -> str:
        return f"{self.name} - {self.zone.name}"
    
    def calculate_cost(self, weight: Decimal, order_value: Decimal) -> Decimal:
        """Calculate shipping cost."""
        if order_value < self.min_order_value:
            return Decimal("0.00")
        if self.max_order_value and order_value > self.max_order_value:
            return Decimal("0.00")
        
        cost = self.base_cost
        if weight and self.cost_per_kg:
            cost += weight * self.cost_per_kg
        return cost
