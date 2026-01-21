"""Session-based cart for anonymous users."""

from decimal import Decimal
from typing import Any


class SessionCart:
    """Session-based shopping cart."""
    
    def __init__(self, request):
        """Initialize cart from session."""
        self.session = request.session
        cart = self.session.get("cart")
        if not cart:
            cart = self.session["cart"] = {}
        self.cart = cart
    
    def add(self, product, quantity=1):
        """Add product to cart."""
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {"quantity": 0, "price": str(product.price)}
        self.cart[product_id]["quantity"] += quantity
        self.save()
    
    def remove(self, product):
        """Remove product from cart."""
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()
    
    def save(self):
        """Mark session as modified."""
        self.session.modified = True
    
    def clear(self):
        """Clear cart."""
        del self.session["cart"]
        self.save()
    
    def __iter__(self):
        """Iterate over items in cart."""
        from ecommerce.products.models import Product
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()
        
        for product in products:
            cart[str(product.id)]["product"] = product
        
        for item in cart.values():
            item["price"] = Decimal(item["price"])
            item["total_price"] = item["price"] * item["quantity"]
            yield item
    
    def __len__(self):
        """Return total quantity."""
        return sum(item["quantity"] for item in self.cart.values())
    
    def get_total_price(self):
        """Calculate total price."""
        return sum(
            Decimal(item["price"]) * item["quantity"] 
            for item in self.cart.values()
        )
