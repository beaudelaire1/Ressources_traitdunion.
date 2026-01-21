"""Shipping cost calculators."""

from decimal import Decimal
from typing import Any

from ecommerce.shipping.models import ShippingMethod, ShippingZone


class ShippingCalculator:
    """Calculate shipping costs."""
    
    @staticmethod
    def get_available_methods(country_code: str, order_value: Decimal) -> list[ShippingMethod]:
        """Get available shipping methods for a country."""
        zones = ShippingZone.objects.filter(
            is_active=True,
            countries__icontains=country_code
        )
        
        methods = ShippingMethod.objects.filter(
            zone__in=zones,
            is_active=True,
            min_order_value__lte=order_value
        ).select_related("zone")
        
        # Filter by max order value
        available = []
        for method in methods:
            if method.max_order_value is None or order_value <= method.max_order_value:
                available.append(method)
        
        return available
    
    @staticmethod
    def calculate_shipping(
        method: ShippingMethod, 
        weight: Decimal, 
        order_value: Decimal
    ) -> dict[str, Any]:
        """Calculate shipping cost for a method."""
        cost = method.calculate_cost(weight, order_value)
        
        return {
            "method": method,
            "cost": cost,
            "estimated_days": method.estimated_days,
            "description": method.description,
        }
    
    @staticmethod
    def get_cheapest_method(
        country_code: str, 
        weight: Decimal, 
        order_value: Decimal
    ) -> dict[str, Any] | None:
        """Get the cheapest available shipping method."""
        methods = ShippingCalculator.get_available_methods(country_code, order_value)
        if not methods:
            return None
        
        costs = [
            ShippingCalculator.calculate_shipping(method, weight, order_value)
            for method in methods
        ]
        
        return min(costs, key=lambda x: x["cost"])
