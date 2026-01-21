"""Checkout views."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import FormView, DetailView

from ecommerce.checkout.models import Order
from ecommerce.checkout.forms import CheckoutForm


class CheckoutView(LoginRequiredMixin, FormView):
    """Checkout process view."""
    template_name = "ecommerce/checkout/checkout.html"
    form_class = CheckoutForm
    
    def form_valid(self, form):
        """Process checkout."""
        # Create order from cart
        # Process payment
        # Redirect to success
        return redirect("ecommerce:checkout_success")


class OrderDetailView(LoginRequiredMixin, DetailView):
    """Order detail view."""
    model = Order
    template_name = "ecommerce/checkout/order_detail.html"
    context_object_name = "order"
