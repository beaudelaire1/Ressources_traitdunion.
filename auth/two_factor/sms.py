"""SMS-based two-factor authentication implementation.

This module provides SMS-based two-factor authentication using Twilio
for sending verification codes to users' phone numbers.
"""

from __future__ import annotations

import secrets
import uuid
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    TwilioClient = None  # type: ignore

User = get_user_model()


class SMSDevice(models.Model):
    """SMS device model for storing user's phone-based 2FA configuration.

    Attributes:
        id: UUID primary key
        user: Associated user
        phone_number: Phone number in E.164 format
        confirmed: Whether phone number is confirmed
        created_at: Creation timestamp
        last_used: Last usage timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sms_devices'
    )
    phone_number = models.CharField(
        _('phone number'),
        max_length=20,
        help_text=_('Phone number in E.164 format (e.g., +15551234567)')
    )
    confirmed = models.BooleanField(
        _('confirmed'),
        default=False,
        help_text=_('Whether phone number has been confirmed')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    last_used = models.DateTimeField(_('last used'), null=True, blank=True)

    class Meta:
        verbose_name = _('SMS device')
        verbose_name_plural = _('SMS devices')
        unique_together = [('user', 'phone_number')]
        indexes = [
            models.Index(fields=['user', 'confirmed']),
            models.Index(fields=['phone_number']),
        ]

    def __str__(self) -> str:
        """Return string representation of SMS device."""
        return f'{self.user.email} - {self.phone_number}'


class SMSVerificationCode(models.Model):
    """SMS verification code model.

    Stores temporary verification codes sent via SMS for authentication.

    Attributes:
        id: UUID primary key
        user: Associated user
        phone_number: Phone number code was sent to
        code: 6-digit verification code (hashed)
        created_at: Creation timestamp
        expires_at: Expiration timestamp
        used: Whether code has been used
        attempts: Number of verification attempts
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sms_verification_codes'
    )
    phone_number = models.CharField(_('phone number'), max_length=20)
    code = models.CharField(_('code'), max_length=128)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    expires_at = models.DateTimeField(_('expires at'))
    used = models.BooleanField(_('used'), default=False)
    attempts = models.IntegerField(_('attempts'), default=0)

    class Meta:
        verbose_name = _('SMS verification code')
        verbose_name_plural = _('SMS verification codes')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'used', 'expires_at']),
        ]

    def __str__(self) -> str:
        """Return string representation of verification code."""
        return f'SMS code for {self.user.email}'

    def is_valid(self) -> bool:
        """Check if code is still valid.

        Returns:
            True if code is valid and not expired, False otherwise
        """
        return (
            not self.used
            and self.attempts < 3
            and timezone.now() < self.expires_at
        )


# SMS authentication functions

def get_twilio_client() -> Any:
    """Get configured Twilio client.

    Returns:
        Twilio Client instance

    Raises:
        ImproperlyConfigured: If Twilio is not configured
        ImportError: If Twilio library is not installed
    """
    if not TWILIO_AVAILABLE:
        raise ImportError('twilio is required for SMS authentication')

    account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
    auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)

    if not account_sid or not auth_token:
        raise ImproperlyConfigured(
            'TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be configured'
        )

    return TwilioClient(account_sid, auth_token)


def send_sms(phone_number: str, message: str) -> bool:
    """Send SMS message using Twilio.

    Args:
        phone_number: Recipient phone number in E.164 format
        message: Message text to send

    Returns:
        True if message was sent successfully, False otherwise
    """
    try:
        client = get_twilio_client()
        from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)

        if not from_number:
            raise ImproperlyConfigured('TWILIO_PHONE_NUMBER must be configured')

        message_obj = client.messages.create(
            body=message,
            from_=from_number,
            to=phone_number
        )

        return message_obj.sid is not None
    except Exception as e:
        # Log error in production
        print(f'Failed to send SMS: {e}')
        return False


def create_sms_device(user: User, phone_number: str) -> SMSDevice:
    """Create SMS device for user.

    Args:
        user: User to create device for
        phone_number: Phone number in E.164 format

    Returns:
        Created SMSDevice instance
    """
    device, created = SMSDevice.objects.get_or_create(
        user=user,
        phone_number=phone_number,
        defaults={'confirmed': False}
    )
    return device


def send_verification_code(user: User, phone_number: str) -> str | None:
    """Send SMS verification code to user.

    Args:
        user: User to send code to
        phone_number: Phone number to send code to

    Returns:
        Plain text verification code if sent successfully, None otherwise
    """
    from django.contrib.auth.hashers import make_password

    # Generate 6-digit code
    code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])

    # Create verification code record
    expires_at = timezone.now() + timedelta(minutes=10)
    SMSVerificationCode.objects.create(
        user=user,
        phone_number=phone_number,
        code=make_password(code),
        expires_at=expires_at
    )

    # Send SMS
    app_name = getattr(settings, 'SMS_APP_NAME', 'Django App')
    message = f'{app_name} verification code: {code}\nValid for 10 minutes.'

    if send_sms(phone_number, message):
        return code
    return None


def verify_sms_code(user: User, phone_number: str, code: str) -> bool:
    """Verify SMS code for user.

    Args:
        user: User to verify code for
        phone_number: Phone number code was sent to
        code: 6-digit verification code

    Returns:
        True if code is valid, False otherwise
    """
    from django.contrib.auth.hashers import check_password

    # Get most recent unused code for this user and phone
    verification_codes = SMSVerificationCode.objects.filter(
        user=user,
        phone_number=phone_number,
        used=False
    ).order_by('-created_at')

    for verification_code in verification_codes:
        if not verification_code.is_valid():
            continue

        # Increment attempts
        verification_code.attempts += 1
        verification_code.save(update_fields=['attempts'])

        # Check code
        if check_password(code, verification_code.code):
            verification_code.used = True
            verification_code.save(update_fields=['used'])
            return True

    return False


def confirm_sms_device(device: SMSDevice, code: str) -> bool:
    """Confirm SMS device by verifying code.

    Args:
        device: SMS device to confirm
        code: 6-digit verification code

    Returns:
        True if confirmation successful, False otherwise
    """
    if device.confirmed:
        return True

    if verify_sms_code(device.user, device.phone_number, code):
        device.confirmed = True
        device.user.two_factor_enabled = True
        device.user.phone_number = device.phone_number
        device.user.save(update_fields=['two_factor_enabled', 'phone_number'])
        device.save(update_fields=['confirmed'])
        return True

    return False


def verify_sms_for_user(user: User, code: str) -> bool:
    """Verify SMS code for user's confirmed devices.

    Args:
        user: User to verify code for
        code: 6-digit verification code

    Returns:
        True if code is valid for any device, False otherwise
    """
    devices = SMSDevice.objects.filter(user=user, confirmed=True)

    for device in devices:
        if verify_sms_code(user, device.phone_number, code):
            device.last_used = timezone.now()
            device.save(update_fields=['last_used'])
            return True

    return False


def disable_sms_for_user(user: User) -> None:
    """Disable SMS authentication for user.

    Deletes all SMS devices and verification codes for the user.

    Args:
        user: User to disable SMS for
    """
    SMSDevice.objects.filter(user=user).delete()
    SMSVerificationCode.objects.filter(user=user).delete()

    user.two_factor_enabled = False
    user.phone_number = ''
    user.save(update_fields=['two_factor_enabled', 'phone_number'])


def send_login_code(user: User) -> bool:
    """Send login verification code to user's confirmed phone.

    Args:
        user: User to send code to

    Returns:
        True if code was sent successfully, False otherwise
    """
    device = SMSDevice.objects.filter(user=user, confirmed=True).first()

    if not device:
        return False

    code = send_verification_code(user, device.phone_number)
    return code is not None


def cleanup_expired_codes() -> int:
    """Delete expired SMS verification codes.

    Returns:
        Number of codes deleted
    """
    expired_codes = SMSVerificationCode.objects.filter(
        expires_at__lt=timezone.now()
    )
    count, _ = expired_codes.delete()
    return count


def get_sms_status(user: User) -> dict[str, Any]:
    """Get SMS authentication status for user.

    Args:
        user: User to check status for

    Returns:
        Dictionary with SMS status information
    """
    devices = SMSDevice.objects.filter(user=user)
    confirmed_devices = devices.filter(confirmed=True)

    return {
        'enabled': user.two_factor_enabled and confirmed_devices.exists(),
        'devices_count': devices.count(),
        'confirmed_devices_count': confirmed_devices.count(),
        'devices': [
            {
                'phone_number': device.phone_number,
                'confirmed': device.confirmed,
                'created_at': device.created_at,
                'last_used': device.last_used,
            }
            for device in devices
        ]
    }


def rate_limit_check(user: User, phone_number: str, minutes: int = 5) -> bool:
    """Check if user has exceeded SMS rate limit.

    Args:
        user: User to check
        phone_number: Phone number to check
        minutes: Time window in minutes

    Returns:
        True if rate limit exceeded, False otherwise
    """
    threshold_time = timezone.now() - timedelta(minutes=minutes)
    recent_codes = SMSVerificationCode.objects.filter(
        user=user,
        phone_number=phone_number,
        created_at__gte=threshold_time
    ).count()

    # Allow max 3 codes per 5 minutes
    return recent_codes >= 3
