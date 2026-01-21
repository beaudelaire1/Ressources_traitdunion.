"""Payment processing utilities."""

from typing import Any
from decimal import Decimal


class PaymentProcessor:
    """Base payment processor."""
    
    def process_payment(self, order: Any, amount: Decimal, payment_method: str) -> dict[str, Any]:
        """Process payment for an order."""
        raise NotImplementedError


class StripePaymentProcessor(PaymentProcessor):
    """Stripe payment processor."""
    
    def process_payment(self, order: Any, amount: Decimal, payment_method: str) -> dict[str, Any]:
        """Process Stripe payment."""
        # Implement Stripe payment logic
        return {
            "success": True,
            "transaction_id": "stripe_transaction_id",
            "message": "Payment successful",
        }


class PayPalPaymentProcessor(PaymentProcessor):
    """PayPal payment processor."""
    
    def process_payment(self, order: Any, amount: Decimal, payment_method: str) -> dict[str, Any]:
        """Process PayPal payment."""
        # Implement PayPal payment logic
        return {
            "success": True,
            "transaction_id": "paypal_transaction_id",
            "message": "Payment successful",
        }
