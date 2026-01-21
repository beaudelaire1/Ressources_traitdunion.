# E-commerce Module

A comprehensive e-commerce solution for Django applications with product management, shopping cart, checkout process, and shipping calculation.

## Features

- **Product Catalog**: Products with categories, variants, and images
- **Inventory Management**: Stock tracking and alerts
- **Shopping Cart**: Session and database-based carts
- **Checkout Process**: Complete order processing
- **Payment Integration**: Pluggable payment processors
- **Shipping**: Zone-based shipping with cost calculation
- **Order Management**: Track orders through fulfillment

## Installation

1. Add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    'ecommerce',
    'ecommerce.products',
    'ecommerce.cart',
    'ecommerce.checkout',
    'ecommerce.shipping',
]
```

2. Configure media files:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

3. Run migrations:

```bash
python manage.py makemigrations ecommerce
python manage.py migrate ecommerce
```

## Quick Start

### Product Management

```python
from ecommerce.products.models import Category, Product, ProductImage
from decimal import Decimal

# Create category
category = Category.objects.create(
    title="Electronics",
    slug="electronics",
    description="Electronic devices and accessories",
)
category.publish()

# Create product
product = Product.objects.create(
    title="Wireless Headphones",
    slug="wireless-headphones",
    sku="WH-001",
    description="Premium wireless headphones with noise cancellation",
    price=Decimal("129.99"),
    compare_price=Decimal("199.99"),
    stock=50,
    category=category,
)
product.publish()

# Add product image
ProductImage.objects.create(
    product=product,
    image="products/headphones.jpg",
    alt_text="Wireless headphones",
    is_primary=True,
)
```

### Product Variants

```python
from ecommerce.products.models import ProductVariant

# Add variants
ProductVariant.objects.create(
    product=product,
    name="Black",
    sku="WH-001-BLK",
    price_adjustment=Decimal("0.00"),
    stock=25,
)

ProductVariant.objects.create(
    product=product,
    name="White",
    sku="WH-001-WHT",
    price_adjustment=Decimal("10.00"),
    stock=25,
)
```

### Shopping Cart

```python
from ecommerce.cart.models import Cart

# Create cart for user
cart, created = Cart.objects.get_or_create(
    user=request.user,
    is_active=True
)

# Add items
cart.add_item(product, quantity=2)

# Get cart totals
total = cart.total
item_count = cart.item_count

# Remove item
cart.remove_item(product)

# Clear cart
cart.clear()
```

### Session Cart (Anonymous Users)

```python
from ecommerce.cart.session_cart import SessionCart

# Initialize session cart
cart = SessionCart(request)

# Add product
cart.add(product, quantity=1)

# Get total
total = cart.get_total_price()

# Iterate over items
for item in cart:
    print(f"{item['product'].title}: {item['quantity']} x ${item['price']}")
```

### Checkout and Orders

```python
from ecommerce.checkout.models import Order

# Create order from cart
order = Order.create_from_cart(
    cart=cart,
    user=request.user,
    billing_name="John Doe",
    billing_email="john@example.com",
    billing_phone="+1-555-1234",
    billing_address="123 Main St, City, State 12345",
    shipping_name="John Doe",
    shipping_address="123 Main St, City, State 12345",
    shipping_method="Standard Shipping",
    shipping_cost=Decimal("10.00"),
)

# Order is automatically created with items
print(f"Order: {order.order_number}")
print(f"Total: ${order.total}")

# Update order status
order.status = "processing"
order.save()
```

### Payment Processing

```python
from ecommerce.checkout.payment import StripePaymentProcessor, PayPalPaymentProcessor
from ecommerce.checkout.models import Payment

# Process payment with Stripe
processor = StripePaymentProcessor()
result = processor.process_payment(
    order=order,
    amount=order.total,
    payment_method="stripe"
)

if result["success"]:
    # Record payment
    Payment.objects.create(
        order=order,
        payment_method="stripe",
        amount=order.total,
        status="completed",
        transaction_id=result["transaction_id"],
    )
```

### Shipping Calculation

```python
from ecommerce.shipping.models import ShippingZone, ShippingMethod
from ecommerce.shipping.calculators import ShippingCalculator
from decimal import Decimal

# Create shipping zone
zone = ShippingZone.objects.create(
    name="United States",
    countries="US",
)

# Create shipping methods
ShippingMethod.objects.create(
    name="Standard Shipping",
    zone=zone,
    base_cost=Decimal("10.00"),
    cost_per_kg=Decimal("2.00"),
    estimated_days=5,
)

ShippingMethod.objects.create(
    name="Express Shipping",
    zone=zone,
    base_cost=Decimal("25.00"),
    cost_per_kg=Decimal("5.00"),
    estimated_days=2,
)

# Calculate shipping
calculator = ShippingCalculator()

# Get available methods
methods = calculator.get_available_methods(
    country_code="US",
    order_value=Decimal("100.00")
)

# Get cheapest option
cheapest = calculator.get_cheapest_method(
    country_code="US",
    weight=Decimal("2.5"),  # kg
    order_value=Decimal("100.00")
)

print(f"Cheapest: {cheapest['method'].name} - ${cheapest['cost']}")
```

### Inventory Management

```python
from ecommerce.products.inventory import InventoryManager

# Check availability
available = InventoryManager.check_availability(product, quantity=5)

# Reserve stock
success = InventoryManager.reserve_stock(product, quantity=5)

# Release stock
InventoryManager.release_stock(product, quantity=5)

# Get low stock products
low_stock = InventoryManager.get_low_stock_products(threshold=10)
```

## Models Reference

### Product
- Basic info (title, slug, SKU, description)
- Pricing (price, compare_price, cost_price)
- Inventory (stock, low_stock_threshold)
- Dimensions (weight, length, width, height)
- Categories and variants
- SEO fields
- Publishing workflow

### Category
- Hierarchical structure
- SEO optimization
- Publishing workflow

### Cart & CartItem
- User or session-based
- Item management
- Total calculation

### Order & OrderItem
- Order tracking
- Billing and shipping info
- Status management
- Payment tracking

### ShippingMethod
- Zone-based shipping
- Cost calculation (base + weight)
- Order value restrictions
- Delivery estimates

## Views

```python
# urls.py
from django.urls import path
from ecommerce.products.views import ProductListView, ProductDetailView
from ecommerce.cart.views import CartDetailView, AddToCartView
from ecommerce.checkout.views import CheckoutView, OrderDetailView

urlpatterns = [
    # Products
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/<slug:slug>/', ProductDetailView.as_view(), name='product_detail'),
    
    # Cart
    path('cart/<int:pk>/', CartDetailView.as_view(), name='cart_detail'),
    path('cart/add/', AddToCartView.as_view(), name='add_to_cart'),
    
    # Checkout
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
]
```

## Admin Interface

The e-commerce module provides comprehensive Django admin integration:

- **Product Admin**: Manage products with inline images and variants
- **Category Admin**: Hierarchical category management
- **Order Admin**: View and manage orders
- **Shipping Admin**: Configure shipping zones and methods

## Templates

### Product List

```django
{% for product in products %}
    <div class="product">
        {% if product.images.first %}
            <img src="{{ product.images.first.image.url }}" alt="{{ product.title }}">
        {% endif %}
        <h3>{{ product.title }}</h3>
        <p>{{ product.short_description }}</p>
        <p class="price">
            ${{ product.price }}
            {% if product.compare_price %}
                <span class="compare">${{ product.compare_price }}</span>
                <span class="discount">{{ product.discount_percentage }}% off</span>
            {% endif %}
        </p>
        <a href="{{ product.get_absolute_url }}">View Details</a>
    </div>
{% endfor %}
```

### Add to Cart

```django
<form method="post" action="{% url 'ecommerce:add_to_cart' %}">
    {% csrf_token %}
    <input type="hidden" name="product_id" value="{{ product.id }}">
    <input type="number" name="quantity" value="1" min="1" max="{{ product.stock }}">
    <button type="submit">Add to Cart</button>
</form>
```

## Best Practices

1. **Always check stock**: Verify stock before allowing purchases
2. **Use variants wisely**: Use variants for size, color options
3. **Set compare prices**: Show original prices to display discounts
4. **Configure shipping zones**: Set up accurate shipping zones
5. **Handle payments securely**: Use established payment processors
6. **Track inventory**: Monitor stock levels and set alerts
7. **Optimize images**: Use appropriate image sizes for products
8. **Enable SEO**: Fill in SEO fields for better visibility

## Extending the Module

### Custom Payment Processors

```python
from ecommerce.checkout.payment import PaymentProcessor

class CustomPaymentProcessor(PaymentProcessor):
    def process_payment(self, order, amount, payment_method):
        # Implement your payment logic
        return {
            "success": True,
            "transaction_id": "custom_id",
            "message": "Payment processed",
        }
```

### Custom Shipping Calculators

```python
class CustomShippingCalculator:
    @staticmethod
    def calculate_shipping(address, items):
        # Custom shipping logic
        return Decimal("15.00")
```

## License

See the main project LICENSE file.
