"""Role-based access control (RBAC) implementation.

This module provides role management functionality including role
assignment, checking, and hierarchical role support.
"""

from __future__ import annotations

import uuid
from typing import Any

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class Role(models.Model):
    """Role model for RBAC.

    Represents a role that can be assigned to users for access control.

    Attributes:
        id: UUID primary key
        name: Unique role name
        display_name: Human-readable role name
        description: Role description
        permissions: Set of permission strings
        is_active: Whether role is active
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        _('name'),
        max_length=100,
        unique=True,
        db_index=True,
        help_text=_('Unique role identifier (e.g., "admin", "moderator")')
    )
    display_name = models.CharField(
        _('display name'),
        max_length=200,
        help_text=_('Human-readable role name')
    )
    description = models.TextField(_('description'), blank=True)
    permissions = models.JSONField(
        _('permissions'),
        default=list,
        blank=True,
        help_text=_('List of permission strings for this role')
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('role')
        verbose_name_plural = _('roles')
        ordering = ['name']
        indexes = [
            models.Index(fields=['name', 'is_active']),
        ]

    def __str__(self) -> str:
        """Return string representation of role."""
        return self.display_name

    def has_permission(self, permission: str) -> bool:
        """Check if role has specific permission.

        Args:
            permission: Permission string to check

        Returns:
            True if role has permission, False otherwise
        """
        return permission in self.permissions

    def add_permission(self, permission: str) -> None:
        """Add permission to role.

        Args:
            permission: Permission string to add
        """
        if permission not in self.permissions:
            self.permissions.append(permission)
            self.save(update_fields=['permissions', 'updated_at'])

    def remove_permission(self, permission: str) -> None:
        """Remove permission from role.

        Args:
            permission: Permission string to remove
        """
        if permission in self.permissions:
            self.permissions.remove(permission)
            self.save(update_fields=['permissions', 'updated_at'])


class UserRole(models.Model):
    """User-Role association model.

    Links users to roles with optional context-specific scope.

    Attributes:
        id: UUID primary key
        user: Associated user
        role: Associated role
        scope: Optional scope for role (e.g., 'project:123')
        granted_at: When role was granted
        granted_by: User who granted the role
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_roles'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='user_roles'
    )
    scope = models.CharField(
        _('scope'),
        max_length=255,
        blank=True,
        help_text=_('Optional scope for role (e.g., "project:123")')
    )
    granted_at = models.DateTimeField(_('granted at'), auto_now_add=True)
    granted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='granted_roles'
    )

    class Meta:
        verbose_name = _('user role')
        verbose_name_plural = _('user roles')
        unique_together = [('user', 'role', 'scope')]
        indexes = [
            models.Index(fields=['user', 'role']),
            models.Index(fields=['user', 'scope']),
        ]

    def __str__(self) -> str:
        """Return string representation of user role."""
        if self.scope:
            return f'{self.user.email} - {self.role.name} ({self.scope})'
        return f'{self.user.email} - {self.role.name}'


# Role management functions

def create_role(
    name: str,
    display_name: str,
    description: str = '',
    permissions: list[str] | None = None
) -> Role:
    """Create a new role.

    Args:
        name: Unique role identifier
        display_name: Human-readable role name
        description: Role description
        permissions: List of permission strings

    Returns:
        Created Role instance
    """
    role = Role.objects.create(
        name=name,
        display_name=display_name,
        description=description,
        permissions=permissions or []
    )
    return role


def assign_role(
    user: User,
    role_name: str,
    scope: str = '',
    granted_by: User | None = None
) -> UserRole:
    """Assign role to user.

    Args:
        user: User to assign role to
        role_name: Name of role to assign
        scope: Optional scope for role
        granted_by: User granting the role

    Returns:
        Created UserRole instance

    Raises:
        Role.DoesNotExist: If role doesn't exist
    """
    role = Role.objects.get(name=role_name, is_active=True)
    user_role, created = UserRole.objects.get_or_create(
        user=user,
        role=role,
        scope=scope,
        defaults={'granted_by': granted_by}
    )
    return user_role


def remove_role(
    user: User,
    role_name: str,
    scope: str = ''
) -> bool:
    """Remove role from user.

    Args:
        user: User to remove role from
        role_name: Name of role to remove
        scope: Optional scope for role

    Returns:
        True if role was removed, False if it didn't exist
    """
    deleted_count, _ = UserRole.objects.filter(
        user=user,
        role__name=role_name,
        scope=scope
    ).delete()
    return deleted_count > 0


def has_role(
    user: User,
    role_name: str,
    scope: str = ''
) -> bool:
    """Check if user has specific role.

    Args:
        user: User to check
        role_name: Name of role to check for
        scope: Optional scope for role

    Returns:
        True if user has role, False otherwise
    """
    return UserRole.objects.filter(
        user=user,
        role__name=role_name,
        role__is_active=True,
        scope=scope
    ).exists()


def get_user_roles(user: User, scope: str = '') -> list[str]:
    """Get all role names for user.

    Args:
        user: User to get roles for
        scope: Optional scope filter

    Returns:
        List of role names
    """
    query = UserRole.objects.filter(
        user=user,
        role__is_active=True
    )
    
    if scope:
        query = query.filter(scope=scope)
    
    return list(query.values_list('role__name', flat=True))


def get_user_permissions(user: User, scope: str = '') -> set[str]:
    """Get all permissions for user based on their roles.

    Args:
        user: User to get permissions for
        scope: Optional scope filter

    Returns:
        Set of permission strings
    """
    query = UserRole.objects.filter(
        user=user,
        role__is_active=True
    ).select_related('role')
    
    if scope:
        query = query.filter(scope=scope)
    
    permissions: set[str] = set()
    for user_role in query:
        permissions.update(user_role.role.permissions)
    
    return permissions


def has_permission(
    user: User,
    permission: str,
    scope: str = ''
) -> bool:
    """Check if user has specific permission.

    Args:
        user: User to check
        permission: Permission string to check for
        scope: Optional scope filter

    Returns:
        True if user has permission, False otherwise
    """
    permissions = get_user_permissions(user, scope)
    return permission in permissions


# Predefined role creation helper

def create_default_roles() -> dict[str, Role]:
    """Create default system roles.

    Creates common roles like admin, moderator, and user if they
    don't already exist.

    Returns:
        Dictionary mapping role names to Role instances
    """
    roles = {}

    # Admin role with full permissions
    admin_role, created = Role.objects.get_or_create(
        name='admin',
        defaults={
            'display_name': 'Administrator',
            'description': 'Full system access',
            'permissions': [
                'users.view',
                'users.create',
                'users.edit',
                'users.delete',
                'roles.manage',
                'content.manage',
                'settings.manage',
            ]
        }
    )
    roles['admin'] = admin_role

    # Moderator role with limited permissions
    moderator_role, created = Role.objects.get_or_create(
        name='moderator',
        defaults={
            'display_name': 'Moderator',
            'description': 'Content moderation access',
            'permissions': [
                'users.view',
                'content.view',
                'content.edit',
                'content.delete',
            ]
        }
    )
    roles['moderator'] = moderator_role

    # Regular user role
    user_role, created = Role.objects.get_or_create(
        name='user',
        defaults={
            'display_name': 'User',
            'description': 'Basic user access',
            'permissions': [
                'profile.view',
                'profile.edit',
                'content.view',
            ]
        }
    )
    roles['user'] = user_role

    return roles
