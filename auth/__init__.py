"""Authentication module for Django applications.

This module provides advanced authentication features including:
- Custom User model with email-based authentication
- OAuth2 social authentication (Google, Facebook, LinkedIn)
- Role-based access control (RBAC)
- Two-factor authentication (TOTP and SMS)
- Custom permission classes

Example:
    To use the custom User model in your Django project::

        # settings.py
        AUTH_USER_MODEL = 'auth.User'

        INSTALLED_APPS = [
            ...
            'auth',
            'auth.social_auth',
            'auth.permissions',
            'auth.two_factor',
        ]
"""

default_app_config = 'auth.apps.AuthConfig'

__version__ = '1.0.0'
__all__ = ['models', 'views', 'forms']
