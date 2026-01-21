"""Django app configuration for auth module."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AuthConfig(AppConfig):
    """Configuration for the auth application."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'auth'
    verbose_name = _('Authentication')

    def ready(self) -> None:
        """Import signal handlers when app is ready."""
        # Import signals here if needed
        pass
