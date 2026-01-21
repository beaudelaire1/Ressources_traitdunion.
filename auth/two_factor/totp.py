"""TOTP (Time-based One-Time Password) authentication implementation.

This module provides TOTP-based two-factor authentication using the
pyotp library for generating and verifying codes.
"""

from __future__ import annotations

import base64
import io
import secrets
import uuid
from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

try:
    import pyotp
    import qrcode
    TOTP_AVAILABLE = True
except ImportError:
    TOTP_AVAILABLE = False
    pyotp = None  # type: ignore
    qrcode = None  # type: ignore

User = get_user_model()


class TOTPDevice(models.Model):
    """TOTP device model for storing user's 2FA configuration.

    Attributes:
        id: UUID primary key
        user: Associated user
        name: Device name (e.g., 'iPhone', 'Google Authenticator')
        secret: Base32-encoded secret key
        confirmed: Whether device is confirmed
        created_at: Creation timestamp
        last_used: Last usage timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='totp_devices'
    )
    name = models.CharField(
        _('device name'),
        max_length=100,
        help_text=_('Friendly name for this device')
    )
    secret = models.CharField(
        _('secret key'),
        max_length=32,
        help_text=_('Base32-encoded secret key')
    )
    confirmed = models.BooleanField(
        _('confirmed'),
        default=False,
        help_text=_('Whether device has been confirmed')
    )
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    last_used = models.DateTimeField(_('last used'), null=True, blank=True)

    class Meta:
        verbose_name = _('TOTP device')
        verbose_name_plural = _('TOTP devices')
        unique_together = [('user', 'name')]
        indexes = [
            models.Index(fields=['user', 'confirmed']),
        ]

    def __str__(self) -> str:
        """Return string representation of TOTP device."""
        return f'{self.user.email} - {self.name}'

    def get_totp(self) -> Any:
        """Get pyotp TOTP instance for this device.

        Returns:
            pyotp.TOTP instance

        Raises:
            ImportError: If pyotp is not installed
        """
        if not TOTP_AVAILABLE:
            raise ImportError('pyotp is required for TOTP authentication')
        return pyotp.TOTP(self.secret)

    def verify_token(self, token: str, tolerance: int = 1) -> bool:
        """Verify TOTP token.

        Args:
            token: 6-digit TOTP code
            tolerance: Number of time steps to check before/after current

        Returns:
            True if token is valid, False otherwise
        """
        if not TOTP_AVAILABLE:
            return False

        totp = self.get_totp()
        is_valid = totp.verify(token, valid_window=tolerance)
        
        if is_valid:
            self.last_used = timezone.now()
            self.save(update_fields=['last_used'])
        
        return is_valid

    def get_provisioning_uri(self) -> str:
        """Get provisioning URI for QR code.

        Returns:
            otpauth:// URI for QR code generation
        """
        if not TOTP_AVAILABLE:
            return ''

        totp = self.get_totp()
        issuer = getattr(settings, 'TOTP_ISSUER_NAME', 'Django App')
        return totp.provisioning_uri(
            name=self.user.email,
            issuer_name=issuer
        )


class BackupCode(models.Model):
    """Backup code model for TOTP recovery.

    Provides one-time use backup codes for account recovery when
    TOTP device is unavailable.

    Attributes:
        id: UUID primary key
        user: Associated user
        code: Hashed backup code
        used: Whether code has been used
        created_at: Creation timestamp
        used_at: Usage timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='backup_codes'
    )
    code = models.CharField(
        _('code'),
        max_length=128,
        help_text=_('Hashed backup code')
    )
    used = models.BooleanField(_('used'), default=False)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    used_at = models.DateTimeField(_('used at'), null=True, blank=True)

    class Meta:
        verbose_name = _('backup code')
        verbose_name_plural = _('backup codes')
        indexes = [
            models.Index(fields=['user', 'used']),
        ]

    def __str__(self) -> str:
        """Return string representation of backup code."""
        status = 'used' if self.used else 'unused'
        return f'Backup code for {self.user.email} ({status})'


# TOTP management functions

def create_totp_device(
    user: User,
    device_name: str = 'Authenticator'
) -> tuple[TOTPDevice, str]:
    """Create a new TOTP device for user.

    Args:
        user: User to create device for
        device_name: Friendly name for device

    Returns:
        Tuple of (TOTPDevice instance, provisioning URI)

    Raises:
        ImportError: If pyotp is not installed
    """
    if not TOTP_AVAILABLE:
        raise ImportError('pyotp is required for TOTP authentication')

    # Generate secret key
    secret = pyotp.random_base32()

    device = TOTPDevice.objects.create(
        user=user,
        name=device_name,
        secret=secret,
        confirmed=False
    )

    return device, device.get_provisioning_uri()


def generate_qr_code(provisioning_uri: str) -> str:
    """Generate QR code image for TOTP provisioning.

    Args:
        provisioning_uri: otpauth:// URI

    Returns:
        Base64-encoded PNG image data

    Raises:
        ImportError: If qrcode is not installed
    """
    if not TOTP_AVAILABLE:
        raise ImportError('qrcode is required for QR code generation')

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(provisioning_uri)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')
    
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    img_str = base64.b64encode(buffer.read()).decode()
    return f'data:image/png;base64,{img_str}'


def confirm_totp_device(device: TOTPDevice, token: str) -> bool:
    """Confirm TOTP device by verifying initial token.

    Args:
        device: TOTP device to confirm
        token: 6-digit verification code

    Returns:
        True if confirmation successful, False otherwise
    """
    if device.confirmed:
        return True

    if device.verify_token(token):
        device.confirmed = True
        device.user.two_factor_enabled = True
        device.user.save(update_fields=['two_factor_enabled'])
        device.save(update_fields=['confirmed'])
        return True

    return False


def verify_totp_for_user(user: User, token: str) -> bool:
    """Verify TOTP token for user.

    Checks token against all confirmed TOTP devices for the user.

    Args:
        user: User to verify token for
        token: 6-digit TOTP code

    Returns:
        True if token is valid for any device, False otherwise
    """
    devices = TOTPDevice.objects.filter(user=user, confirmed=True)
    
    for device in devices:
        if device.verify_token(token):
            return True
    
    return False


def disable_totp_for_user(user: User) -> None:
    """Disable TOTP authentication for user.

    Deletes all TOTP devices and backup codes for the user.

    Args:
        user: User to disable TOTP for
    """
    TOTPDevice.objects.filter(user=user).delete()
    BackupCode.objects.filter(user=user).delete()
    
    user.two_factor_enabled = False
    user.save(update_fields=['two_factor_enabled'])


def generate_backup_codes(user: User, count: int = 10) -> list[str]:
    """Generate backup codes for user.

    Args:
        user: User to generate codes for
        count: Number of codes to generate

    Returns:
        List of plain-text backup codes (store these securely!)
    """
    from django.contrib.auth.hashers import make_password

    # Delete existing backup codes
    BackupCode.objects.filter(user=user).delete()

    codes = []
    for _ in range(count):
        # Generate 8-character alphanumeric code
        code = secrets.token_hex(4).upper()
        codes.append(code)

        # Store hashed version
        BackupCode.objects.create(
            user=user,
            code=make_password(code)
        )

    return codes


def verify_backup_code(user: User, code: str) -> bool:
    """Verify and consume backup code.

    Args:
        user: User to verify code for
        code: Backup code to verify

    Returns:
        True if code is valid and unused, False otherwise
    """
    from django.contrib.auth.hashers import check_password

    backup_codes = BackupCode.objects.filter(user=user, used=False)
    
    for backup_code in backup_codes:
        if check_password(code, backup_code.code):
            backup_code.used = True
            backup_code.used_at = timezone.now()
            backup_code.save(update_fields=['used', 'used_at'])
            return True
    
    return False


def get_totp_status(user: User) -> dict[str, Any]:
    """Get TOTP authentication status for user.

    Args:
        user: User to check status for

    Returns:
        Dictionary with TOTP status information
    """
    devices = TOTPDevice.objects.filter(user=user)
    confirmed_devices = devices.filter(confirmed=True)
    unused_backup_codes = BackupCode.objects.filter(user=user, used=False).count()

    return {
        'enabled': user.two_factor_enabled,
        'devices_count': devices.count(),
        'confirmed_devices_count': confirmed_devices.count(),
        'backup_codes_remaining': unused_backup_codes,
        'devices': [
            {
                'name': device.name,
                'confirmed': device.confirmed,
                'created_at': device.created_at,
                'last_used': device.last_used,
            }
            for device in devices
        ]
    }
