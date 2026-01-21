"""Custom User model and authentication-related models.

This module provides a custom User model that uses email as the primary
identifier instead of username, along with supporting models for authentication.
"""

from __future__ import annotations

import uuid
from typing import Any

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.mail import send_mail
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom manager for User model with email-based authentication."""

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any
    ) -> User:
        """Create and save a regular user with the given email and password.

        Args:
            email: User's email address
            password: User's password (will be hashed)
            **extra_fields: Additional fields for the user model

        Returns:
            Created User instance

        Raises:
            ValueError: If email is not provided
        """
        if not email:
            raise ValueError(_('The Email field must be set'))
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any
    ) -> User:
        """Create and save a superuser with the given email and password.

        Args:
            email: Superuser's email address
            password: Superuser's password (will be hashed)
            **extra_fields: Additional fields for the user model

        Returns:
            Created User instance with superuser privileges

        Raises:
            ValueError: If is_staff or is_superuser is not True
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model using email as the unique identifier.

    Attributes:
        id: UUID primary key
        email: Unique email address (used for authentication)
        first_name: User's first name
        last_name: User's last name
        is_staff: Designates whether user can access admin site
        is_active: Designates whether user account is active
        is_verified: Designates whether email is verified
        date_joined: Timestamp when user joined
        last_login: Timestamp of last login
        two_factor_enabled: Whether 2FA is enabled for this user
        phone_number: Phone number for SMS 2FA
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name=_('ID')
    )
    email = models.EmailField(
        _('email address'),
        unique=True,
        db_index=True,
        error_messages={
            'unique': _('A user with that email already exists.'),
        }
    )
    first_name = models.CharField(_('first name'), max_length=150, blank=True)
    last_name = models.CharField(_('last name'), max_length=150, blank=True)
    is_staff = models.BooleanField(
        _('staff status'),
        default=False,
        help_text=_('Designates whether the user can log into this admin site.')
    )
    is_active = models.BooleanField(
        _('active'),
        default=True,
        help_text=_(
            'Designates whether this user should be treated as active. '
            'Unselect this instead of deleting accounts.'
        )
    )
    is_verified = models.BooleanField(
        _('verified'),
        default=False,
        help_text=_('Designates whether the user has verified their email address.')
    )
    date_joined = models.DateTimeField(_('date joined'), default=timezone.now)
    two_factor_enabled = models.BooleanField(
        _('two-factor authentication enabled'),
        default=False
    )
    phone_number = models.CharField(
        _('phone number'),
        max_length=20,
        blank=True,
        help_text=_('Phone number for SMS two-factor authentication')
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active', 'is_verified']),
        ]

    def __str__(self) -> str:
        """Return string representation of user."""
        return self.email

    def get_full_name(self) -> str:
        """Return the first_name plus the last_name, with a space in between.

        Returns:
            User's full name
        """
        full_name = f'{self.first_name} {self.last_name}'.strip()
        return full_name or self.email

    def get_short_name(self) -> str:
        """Return the short name for the user.

        Returns:
            User's first name or email if no first name
        """
        return self.first_name or self.email

    def email_user(
        self,
        subject: str,
        message: str,
        from_email: str | None = None,
        **kwargs: Any
    ) -> int:
        """Send an email to this user.

        Args:
            subject: Email subject
            message: Email message body
            from_email: Sender email address
            **kwargs: Additional arguments for send_mail

        Returns:
            Number of emails sent (0 or 1)
        """
        return send_mail(subject, message, from_email, [self.email], **kwargs)


class SocialAccount(models.Model):
    """Model for storing social authentication provider accounts.

    Attributes:
        user: Associated User instance
        provider: Social auth provider (google, facebook, linkedin)
        provider_user_id: User ID from the provider
        access_token: OAuth2 access token
        refresh_token: OAuth2 refresh token (if available)
        expires_at: Token expiration timestamp
        extra_data: Additional provider-specific data
    """

    PROVIDER_CHOICES = [
        ('google', _('Google')),
        ('facebook', _('Facebook')),
        ('linkedin', _('LinkedIn')),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='social_accounts'
    )
    provider = models.CharField(
        _('provider'),
        max_length=50,
        choices=PROVIDER_CHOICES,
        db_index=True
    )
    provider_user_id = models.CharField(
        _('provider user ID'),
        max_length=255,
        db_index=True
    )
    access_token = models.TextField(_('access token'))
    refresh_token = models.TextField(_('refresh token'), blank=True)
    expires_at = models.DateTimeField(_('expires at'), null=True, blank=True)
    extra_data = models.JSONField(_('extra data'), default=dict, blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)

    class Meta:
        verbose_name = _('social account')
        verbose_name_plural = _('social accounts')
        unique_together = [('provider', 'provider_user_id')]
        indexes = [
            models.Index(fields=['user', 'provider']),
            models.Index(fields=['provider', 'provider_user_id']),
        ]

    def __str__(self) -> str:
        """Return string representation of social account."""
        return f'{self.user.email} - {self.provider}'

    def is_token_expired(self) -> bool:
        """Check if the access token has expired.

        Returns:
            True if token is expired, False otherwise
        """
        if self.expires_at is None:
            return False
        return timezone.now() >= self.expires_at


class PasswordResetToken(models.Model):
    """Model for storing password reset tokens.

    Attributes:
        user: Associated User instance
        token: Unique reset token
        created_at: Token creation timestamp
        expires_at: Token expiration timestamp
        used: Whether token has been used
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_reset_tokens'
    )
    token = models.CharField(_('token'), max_length=255, unique=True, db_index=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    expires_at = models.DateTimeField(_('expires at'))
    used = models.BooleanField(_('used'), default=False)

    class Meta:
        verbose_name = _('password reset token')
        verbose_name_plural = _('password reset tokens')
        ordering = ['-created_at']

    def __str__(self) -> str:
        """Return string representation of token."""
        return f'Reset token for {self.user.email}'

    def is_valid(self) -> bool:
        """Check if token is still valid.

        Returns:
            True if token is valid and not expired, False otherwise
        """
        return not self.used and timezone.now() < self.expires_at


class EmailVerificationToken(models.Model):
    """Model for storing email verification tokens.

    Attributes:
        user: Associated User instance
        token: Unique verification token
        created_at: Token creation timestamp
        expires_at: Token expiration timestamp
        verified: Whether token has been verified
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='email_verification_tokens'
    )
    token = models.CharField(_('token'), max_length=255, unique=True, db_index=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    expires_at = models.DateTimeField(_('expires at'))
    verified = models.BooleanField(_('verified'), default=False)

    class Meta:
        verbose_name = _('email verification token')
        verbose_name_plural = _('email verification tokens')
        ordering = ['-created_at']

    def __str__(self) -> str:
        """Return string representation of token."""
        return f'Verification token for {self.user.email}'

    def is_valid(self) -> bool:
        """Check if token is still valid.

        Returns:
            True if token is valid and not expired, False otherwise
        """
        return not self.verified and timezone.now() < self.expires_at
