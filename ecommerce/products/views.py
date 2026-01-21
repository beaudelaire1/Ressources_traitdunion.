"""Views for product catalog."""

from django.db.models import QuerySet
from django.views.generic import ListView, DetailView

from ecommerce.products.models import Product, Category


class ProductListView(ListView):
    """List view for products."""
    
    model = Product
    template_name = "ecommerce/products/product_list.html"
    context_object_name = "products"
    paginate_by = 24
    
    def get_queryset(self) -> QuerySet[Product]:
        """Get published products."""
        return Product.objects.filter(
            is_published=True, is_deleted=False
        ).select_related("category").prefetch_related("images")


class ProductDetailView(DetailView):
    """Detail view for a product."""
    
    model = Product
    template_name = "ecommerce/products/product_detail.html"
    context_object_name = "product"
    
    def get_queryset(self) -> QuerySet[Product]:
        """Get published products with related data."""
        return Product.objects.filter(
            is_published=True, is_deleted=False
        ).prefetch_related("images", "variants")


class CategoryDetailView(DetailView):
    """Detail view for a category."""
    
    model = Category
    template_name = "ecommerce/products/category_detail.html"
    context_object_name = "category"
    
    def get_queryset(self) -> QuerySet[Category]:
        """Get published categories."""
        return Category.objects.filter(is_published=True)
