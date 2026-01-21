"""Permission handling mixins for Django views.

This module provides advanced permission checking mixins with
support for object-level permissions and custom permission logic.
"""

from typing import Any

from django.contrib.auth.mixins import AccessMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse


class PermissionMixin(AccessMixin):
    """Advanced permission checking mixin with object-level permissions.
    
    Provides flexible permission checking including:
    - Multiple permission requirements
    - Object-level permissions
    - Custom permission logic
    - User group checking
    
    Attributes:
        required_permissions: List of required permission strings.
        permission_type: 'all' requires all permissions, 'any' requires at least one.
        check_object_permission: Whether to check object-level permissions.
        allowed_groups: List of group names that are allowed access.
    
    Example:
        class ArticleUpdateView(PermissionMixin, UpdateView):
            model = Article
            required_permissions = ['articles.change_article']
            check_object_permission = True
            
            def has_object_permission(self, obj):
                return obj.author == self.request.user or self.request.user.is_staff
    """

    required_permissions: list[str] = []
    permission_type: str = "all"  # 'all' or 'any'
    check_object_permission: bool = False
    allowed_groups: list[str] = []

    def dispatch(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """Check permissions before dispatching the request.
        
        Args:
            request: The HTTP request.
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
            
        Returns:
            HttpResponse from the view or redirect to login.
            
        Raises:
            PermissionDenied: If user doesn't have required permissions.
        """
        if not request.user.is_authenticated:
            return self.handle_no_permission()
            
        if not self.has_permission():
            return self.handle_no_permission()
            
        if self.check_object_permission and hasattr(self, "get_object"):
            obj = self.get_object()
            if not self.has_object_permission(obj):
                raise PermissionDenied("You don't have permission to access this object.")
                
        return super().dispatch(request, *args, **kwargs)

    def has_permission(self) -> bool:
        """Check if user has the required permissions.
        
        Returns:
            True if user has required permissions, False otherwise.
        """
        user = self.request.user
        
        # Superusers always have permission
        if user.is_superuser:
            return True
            
        # Check group membership
        if self.allowed_groups:
            user_groups = set(user.groups.values_list("name", flat=True))
            if user_groups.intersection(self.allowed_groups):
                return True
                
        # Check permissions
        if not self.required_permissions:
            return True
            
        if self.permission_type == "all":
            return user.has_perms(self.required_permissions)
        elif self.permission_type == "any":
            return any(user.has_perm(perm) for perm in self.required_permissions)
            
        return False

    def has_object_permission(self, obj: Any) -> bool:
        """Check if user has permission for the specific object.
        
        Override this method to implement custom object-level permission logic.
        
        Args:
            obj: The object to check permissions for.
            
        Returns:
            True if user has permission for the object, False otherwise.
        """
        return True


class PermissionRequiredMixin(PermissionMixin):
    """Simplified permission mixin that requires specific permissions.
    
    A more opinionated version of PermissionMixin that enforces
    permission checking.
    
    Attributes:
        permission_required: String or list of required permissions.
    
    Example:
        class ArticleDeleteView(PermissionRequiredMixin, DeleteView):
            model = Article
            permission_required = 'articles.delete_article'
            
        # Multiple permissions
        class AdminView(PermissionRequiredMixin, TemplateView):
            permission_required = [
                'articles.change_article',
                'articles.delete_article',
            ]
    """

    permission_required: str | list[str] = []

    def get_required_permissions(self) -> list[str]:
        """Get the list of required permissions.
        
        Returns:
            List of permission strings.
        """
        if isinstance(self.permission_required, str):
            return [self.permission_required]
        return list(self.permission_required)

    def has_permission(self) -> bool:
        """Check if user has the required permissions.
        
        Returns:
            True if user has required permissions, False otherwise.
        """
        self.required_permissions = self.get_required_permissions()
        return super().has_permission()
