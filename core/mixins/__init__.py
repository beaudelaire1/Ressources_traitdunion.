"""View and form mixins for Django applications.

This module provides mixins for views and forms:
- AjaxFormMixin: Handle AJAX form submissions
- HTMXResponseMixin: Return different templates for HTMX requests
- PermissionMixin: Advanced permission checking
"""

from .ajax_mixin import AjaxFormMixin
from .htmx_mixin import HTMXResponseMixin
from .permission_mixin import PermissionMixin, PermissionRequiredMixin

__all__ = [
    "AjaxFormMixin",
    "HTMXResponseMixin",
    "PermissionMixin",
    "PermissionRequiredMixin",
]
