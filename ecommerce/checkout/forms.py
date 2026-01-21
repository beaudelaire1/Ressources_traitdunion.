"""Checkout forms."""

from django import forms
from ecommerce.checkout.models import Order


class CheckoutForm(forms.ModelForm):
    """Form for checkout process."""
    
    class Meta:
        model = Order
        fields = [
            "billing_name", "billing_email", "billing_phone", "billing_address",
            "shipping_name", "shipping_address", "notes",
        ]
        widgets = {
            "billing_address": forms.Textarea(attrs={"rows": 3}),
            "shipping_address": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }
