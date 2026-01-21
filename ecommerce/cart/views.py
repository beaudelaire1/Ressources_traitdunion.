"""Cart views."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import DetailView, View
from django.http import HttpResponse

from ecommerce.cart.models import Cart
from ecommerce.products.models import Product


class CartDetailView(DetailView):
    """Display shopping cart."""
    model = Cart
    template_name = "ecommerce/cart/cart_detail.html"
    context_object_name = "cart"


class AddToCartView(View):
    """Add product to cart."""
    
    def post(self, request, *args, **kwargs) -> HttpResponse:
        """Add product to cart."""
        product_id = request.POST.get("product_id")
        quantity = int(request.POST.get("quantity", 1))
        
        # Get or create cart
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user, is_active=True)
        else:
            session_key = request.session.session_key or request.session.create()
            cart, _ = Cart.objects.get_or_create(session_key=session_key, is_active=True)
        
        # Add item
        product = Product.objects.get(pk=product_id)
        cart.add_item(product, quantity)
        
        return redirect("ecommerce:cart_detail", pk=cart.pk)
