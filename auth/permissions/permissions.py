"""Custom permission classes for Django and Django REST Framework.

This module provides permission classes for implementing fine-grained
access control in Django views and DRF API views.
"""

from __future__ import annotations

from typing import Any

from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest

try:
    from rest_framework.permissions import BasePermission
    from rest_framework.request import Request
    from rest_framework.views import APIView
    DRF_AVAILABLE = True
except ImportError:
    DRF_AVAILABLE = False
    BasePermission = object  # type: ignore
    Request = Any  # type: ignore
    APIView = Any  # type: ignore


class IsVerifiedUser(UserPassesTestMixin):
    """Django mixin requiring verified email address.

    This mixin ensures that only users with verified email addresses
    can access the view.

    Example:
        class MyView(IsVerifiedUser, View):
            def get(self, request):
                return HttpResponse('Verified users only')
    """

    def test_func(self) -> bool:
        """Test if user has verified email.

        Returns:
            True if user is verified, False otherwise
        """
        return (
            self.request.user.is_authenticated
            and self.request.user.is_verified
        )


class HasRoleMixin(UserPassesTestMixin):
    """Django mixin for role-based access control.

    This mixin checks if the authenticated user has any of the
    required roles specified in the view.

    Attributes:
        required_roles: List of role names that are allowed access

    Example:
        class AdminView(HasRoleMixin, View):
            required_roles = ['admin', 'superuser']

            def get(self, request):
                return HttpResponse('Admin users only')
    """

    required_roles: list[str] = []

    def test_func(self) -> bool:
        """Test if user has required role.

        Returns:
            True if user has any of the required roles, False otherwise
        """
        if not self.request.user.is_authenticated:
            return False

        if not self.required_roles:
            return True

        from .roles import get_user_roles

        user_roles = get_user_roles(self.request.user)
        return any(role in user_roles for role in self.required_roles)


if DRF_AVAILABLE:
    class IsVerifiedUserPermission(BasePermission):
        """DRF permission requiring verified email address.

        This permission class ensures that only users with verified
        email addresses can access the API endpoint.

        Example:
            class MyAPIView(APIView):
                permission_classes = [IsVerifiedUserPermission]

                def get(self, request):
                    return Response({'message': 'Verified users only'})
        """

        message = 'You must verify your email address to access this resource.'

        def has_permission(self, request: Request, view: APIView) -> bool:
            """Check if user has verified email.

            Args:
                request: DRF request object
                view: API view being accessed

            Returns:
                True if user is verified, False otherwise
            """
            return (
                request.user.is_authenticated
                and getattr(request.user, 'is_verified', False)
            )


    class HasRolePermission(BasePermission):
        """DRF permission for role-based access control.

        This permission class checks if the authenticated user has any
        of the required roles specified in the view.

        Attributes:
            required_roles: List of role names that are allowed access

        Example:
            class AdminAPIView(APIView):
                permission_classes = [HasRolePermission]
                required_roles = ['admin', 'superuser']

                def get(self, request):
                    return Response({'message': 'Admin users only'})
        """

        message = 'You do not have permission to access this resource.'

        def has_permission(self, request: Request, view: APIView) -> bool:
            """Check if user has required role.

            Args:
                request: DRF request object
                view: API view being accessed

            Returns:
                True if user has any of the required roles, False otherwise
            """
            if not request.user.is_authenticated:
                return False

            required_roles = getattr(view, 'required_roles', [])
            if not required_roles:
                return True

            from .roles import get_user_roles

            user_roles = get_user_roles(request.user)
            return any(role in user_roles for role in required_roles)


    class IsOwnerPermission(BasePermission):
        """DRF permission requiring object ownership.

        This permission class checks if the user is the owner of the
        object being accessed. The object must have a 'user' or 'owner'
        attribute.

        Example:
            class MyModelViewSet(ModelViewSet):
                permission_classes = [IsOwnerPermission]
                queryset = MyModel.objects.all()
                serializer_class = MyModelSerializer
        """

        message = 'You must be the owner of this object to access it.'

        def has_object_permission(
            self,
            request: Request,
            view: APIView,
            obj: Any
        ) -> bool:
            """Check if user owns the object.

            Args:
                request: DRF request object
                view: API view being accessed
                obj: Object being accessed

            Returns:
                True if user owns the object, False otherwise
            """
            if not request.user.is_authenticated:
                return False

            # Try to find owner attribute
            owner = getattr(obj, 'user', None) or getattr(obj, 'owner', None)
            if owner is None:
                return False

            return owner == request.user


    class IsOwnerOrReadOnlyPermission(BasePermission):
        """DRF permission allowing read-only for everyone, write for owners.

        This permission class allows anyone to read objects, but only
        the owner can modify them.

        Example:
            class MyModelViewSet(ModelViewSet):
                permission_classes = [IsOwnerOrReadOnlyPermission]
                queryset = MyModel.objects.all()
                serializer_class = MyModelSerializer
        """

        message = 'You must be the owner of this object to modify it.'

        def has_object_permission(
            self,
            request: Request,
            view: APIView,
            obj: Any
        ) -> bool:
            """Check if user can access object.

            Args:
                request: DRF request object
                view: API view being accessed
                obj: Object being accessed

            Returns:
                True if user can access object, False otherwise
            """
            # Read permissions are allowed to any request
            if request.method in ('GET', 'HEAD', 'OPTIONS'):
                return True

            # Write permissions only for owner
            if not request.user.is_authenticated:
                return False

            owner = getattr(obj, 'user', None) or getattr(obj, 'owner', None)
            if owner is None:
                return False

            return owner == request.user


    class IsTwoFactorAuthenticated(BasePermission):
        """DRF permission requiring two-factor authentication.

        This permission class ensures that only users who have completed
        two-factor authentication can access the endpoint.

        Example:
            class SecureAPIView(APIView):
                permission_classes = [IsTwoFactorAuthenticated]

                def get(self, request):
                    return Response({'message': '2FA verified users only'})
        """

        message = 'Two-factor authentication is required to access this resource.'

        def has_permission(self, request: Request, view: APIView) -> bool:
            """Check if user has completed 2FA.

            Args:
                request: DRF request object
                view: API view being accessed

            Returns:
                True if user has completed 2FA, False otherwise
            """
            if not request.user.is_authenticated:
                return False

            # Check if 2FA is enabled and verified in session
            if not getattr(request.user, 'two_factor_enabled', False):
                return False

            return request.session.get('two_factor_verified', False)


def require_role(*roles: str):
    """Decorator for function-based views requiring specific roles.

    This decorator checks if the authenticated user has any of the
    specified roles before allowing access to the view.

    Args:
        *roles: Role names that are allowed access

    Returns:
        Decorated view function

    Example:
        @require_role('admin', 'moderator')
        def admin_view(request):
            return HttpResponse('Admin users only')
    """
    def decorator(view_func):
        def wrapper(request: HttpRequest, *args, **kwargs):
            if not request.user.is_authenticated:
                raise PermissionDenied('Authentication required')

            from .roles import get_user_roles

            user_roles = get_user_roles(request.user)
            if not any(role in user_roles for role in roles):
                raise PermissionDenied(
                    f'You must have one of these roles: {", ".join(roles)}'
                )

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_verified_email(view_func):
    """Decorator for function-based views requiring verified email.

    This decorator checks if the authenticated user has a verified
    email address before allowing access to the view.

    Args:
        view_func: View function to decorate

    Returns:
        Decorated view function

    Example:
        @require_verified_email
        def verified_only_view(request):
            return HttpResponse('Verified users only')
    """
    def wrapper(request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied('Authentication required')

        if not request.user.is_verified:
            raise PermissionDenied('Email verification required')

        return view_func(request, *args, **kwargs)
    return wrapper
