"""E-commerce module for Django applications.

This module provides a complete e-commerce solution with product management,
shopping cart, checkout process, and shipping calculation.

Features:
    - Product catalog with categories and variants
    - Inventory management
    - Shopping cart (session and database)
    - Checkout with multiple payment methods
    - Order management
    - Shipping calculation

Example:
    from ecommerce.products.models import Product, Category
    from ecommerce.cart.models import Cart
    from ecommerce.checkout.models import Order
    
    # Create a product
    product = Product.objects.create(
        name="Blue Widget",
        slug="blue-widget",
        price=29.99,
        stock=100,
    )
    
    # Add to cart
    cart = Cart.get_or_create_cart(request)
    cart.add_item(product, quantity=2)
    
    # Create order
    order = Order.create_from_cart(cart, user=request.user)
"""

default_app_config = "ecommerce.apps.EcommerceConfig"

__version__ = "1.0.0"
