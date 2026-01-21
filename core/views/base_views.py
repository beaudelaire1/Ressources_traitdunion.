"""Enhanced base views with additional functionality.

This module provides enhanced versions of Django's generic views
with added features like better context, messaging, and filtering.
"""

from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Q, QuerySet
from django.views.generic import CreateView, DeleteView, ListView, UpdateView


class EnhancedListView(ListView):
    """Enhanced ListView with search, filtering, and pagination.
    
    Provides built-in support for search functionality, custom
    filtering, and enhanced pagination.
    
    Attributes:
        search_fields: List of model fields to search.
        filter_fields: Dictionary of field filters.
        default_ordering: Default ordering for queryset.
        paginate_by: Number of items per page.
    
    Example:
        class ArticleListView(EnhancedListView):
            model = Article
            template_name = "articles/list.html"
            search_fields = ['title', 'content']
            filter_fields = {'category': 'category__slug'}
            default_ordering = ['-created_at']
            paginate_by = 20
            
        # URL: /articles/?search=django&category=tutorials
    """

    search_fields: list[str] = []
    filter_fields: dict[str, str] = {}
    default_ordering: list[str] = []
    paginate_by: int = 25

    def get_queryset(self) -> QuerySet:
        """Get the queryset with search and filters applied.
        
        Returns:
            Filtered and ordered QuerySet.
        """
        queryset = super().get_queryset()
        
        # Apply default ordering
        if self.default_ordering:
            queryset = queryset.order_by(*self.default_ordering)
        
        # Apply search
        search_query = self.request.GET.get("search", "").strip()
        if search_query and self.search_fields:
            search_filter = Q()
            for field in self.search_fields:
                search_filter |= Q(**{f"{field}__icontains": search_query})
            queryset = queryset.filter(search_filter)
        
        # Apply filters
        for param, field in self.filter_fields.items():
            value = self.request.GET.get(param)
            if value:
                queryset = queryset.filter(**{field: value})
        
        return queryset

    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add search and filter context.
        
        Args:
            **kwargs: Additional context variables.
            
        Returns:
            Context dictionary with search/filter data.
        """
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("search", "")
        context["active_filters"] = {
            key: self.request.GET.get(key)
            for key in self.filter_fields.keys()
            if self.request.GET.get(key)
        }
        return context


class EnhancedCreateView(LoginRequiredMixin, CreateView):
    """Enhanced CreateView with automatic user assignment and messaging.
    
    Automatically assigns the current user to the created object
    if it has a user/author field.
    
    Attributes:
        success_message: Message to display on successful creation.
        user_field: Name of the field to store the user (default: 'user').
    
    Example:
        class ArticleCreateView(EnhancedCreateView):
            model = Article
            form_class = ArticleForm
            template_name = "articles/form.html"
            success_url = reverse_lazy('article-list')
            success_message = "Article created successfully!"
            user_field = 'author'  # If model uses 'author' instead of 'user'
    """

    success_message: str = "Object created successfully"
    user_field: str = "user"

    def form_valid(self, form) -> Any:
        """Handle valid form with user assignment.
        
        Args:
            form: The validated form instance.
            
        Returns:
            HttpResponse from parent class.
        """
        # Assign current user if field exists
        if hasattr(form.instance, self.user_field):
            setattr(form.instance, self.user_field, self.request.user)
        
        response = super().form_valid(form)
        
        # Add success message
        if self.success_message:
            messages.success(self.request, self.success_message)
        
        return response

    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add form context data.
        
        Args:
            **kwargs: Additional context variables.
            
        Returns:
            Context dictionary.
        """
        context = super().get_context_data(**kwargs)
        context["form_title"] = getattr(self, "form_title", "Create")
        context["submit_text"] = getattr(self, "submit_text", "Create")
        return context


class EnhancedUpdateView(LoginRequiredMixin, UpdateView):
    """Enhanced UpdateView with permission checking and messaging.
    
    Provides automatic permission checking to ensure users can
    only edit their own objects.
    
    Attributes:
        success_message: Message to display on successful update.
        check_ownership: Whether to check object ownership.
        user_field: Name of the field to check for ownership.
    
    Example:
        class ArticleUpdateView(EnhancedUpdateView):
            model = Article
            form_class = ArticleForm
            template_name = "articles/form.html"
            success_message = "Article updated successfully!"
            check_ownership = True
            user_field = 'author'
    """

    success_message: str = "Object updated successfully"
    check_ownership: bool = True
    user_field: str = "user"

    def get_queryset(self) -> QuerySet:
        """Get queryset filtered by ownership if required.
        
        Returns:
            Filtered QuerySet.
        """
        queryset = super().get_queryset()
        
        # Filter by ownership unless user is staff
        if self.check_ownership and not self.request.user.is_staff:
            if hasattr(queryset.model, self.user_field):
                queryset = queryset.filter(**{self.user_field: self.request.user})
        
        return queryset

    def form_valid(self, form) -> Any:
        """Handle valid form with messaging.
        
        Args:
            form: The validated form instance.
            
        Returns:
            HttpResponse from parent class.
        """
        response = super().form_valid(form)
        
        if self.success_message:
            messages.success(self.request, self.success_message)
        
        return response

    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add form context data.
        
        Args:
            **kwargs: Additional context variables.
            
        Returns:
            Context dictionary.
        """
        context = super().get_context_data(**kwargs)
        context["form_title"] = getattr(self, "form_title", "Edit")
        context["submit_text"] = getattr(self, "submit_text", "Update")
        return context


class EnhancedDeleteView(LoginRequiredMixin, DeleteView):
    """Enhanced DeleteView with permission checking and messaging.
    
    Provides automatic permission checking and success messaging.
    
    Attributes:
        success_message: Message to display on successful deletion.
        check_ownership: Whether to check object ownership.
        user_field: Name of the field to check for ownership.
    
    Example:
        class ArticleDeleteView(EnhancedDeleteView):
            model = Article
            template_name = "articles/confirm_delete.html"
            success_url = reverse_lazy('article-list')
            success_message = "Article deleted successfully!"
            check_ownership = True
    """

    success_message: str = "Object deleted successfully"
    check_ownership: bool = True
    user_field: str = "user"

    def get_queryset(self) -> QuerySet:
        """Get queryset filtered by ownership if required.
        
        Returns:
            Filtered QuerySet.
        """
        queryset = super().get_queryset()
        
        # Filter by ownership unless user is staff
        if self.check_ownership and not self.request.user.is_staff:
            if hasattr(queryset.model, self.user_field):
                queryset = queryset.filter(**{self.user_field: self.request.user})
        
        return queryset

    def delete(self, request, *args, **kwargs) -> Any:
        """Handle deletion with messaging.
        
        Args:
            request: The HTTP request.
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
            
        Returns:
            HttpResponse from parent class.
        """
        response = super().delete(request, *args, **kwargs)
        
        if self.success_message:
            messages.success(request, self.success_message)
        
        return response

    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add deletion context data.
        
        Args:
            **kwargs: Additional context variables.
            
        Returns:
            Context dictionary.
        """
        context = super().get_context_data(**kwargs)
        context["delete_title"] = getattr(
            self, "delete_title", f"Delete {self.object}"
        )
        return context
