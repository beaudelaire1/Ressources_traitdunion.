"""Admin configuration for auth module."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import (
    EmailVerificationToken,
    PasswordResetToken,
    SocialAccount,
    User,
)
from .permissions.roles import Role, UserRole
from .two_factor.totp import BackupCode, TOTPDevice
from .two_factor.sms import SMSDevice, SMSVerificationCode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for custom User model."""

    list_display = (
        'email', 'first_name', 'last_name', 'is_verified',
        'two_factor_enabled', 'is_staff', 'is_active', 'date_joined'
    )
    list_filter = (
        'is_staff', 'is_superuser', 'is_active',
        'is_verified', 'two_factor_enabled', 'date_joined'
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone_number')}),
        (_('Permissions'), {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'is_verified', 'groups', 'user_permissions'
            )
        }),
        (_('Two-Factor Authentication'), {'fields': ('two_factor_enabled',)}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'password1', 'password2',
                'first_name', 'last_name', 'is_staff'
            ),
        }),
    )


@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    """Admin interface for SocialAccount model."""

    list_display = ('user', 'provider', 'provider_user_id', 'created_at', 'updated_at')
    list_filter = ('provider', 'created_at')
    search_fields = ('user__email', 'provider_user_id')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {'fields': ('user', 'provider', 'provider_user_id')}),
        (_('OAuth2 Tokens'), {'fields': ('access_token', 'refresh_token', 'expires_at')}),
        (_('Extra Data'), {'fields': ('extra_data',)}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    """Admin interface for PasswordResetToken model."""

    list_display = ('user', 'created_at', 'expires_at', 'used')
    list_filter = ('used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'token')
    readonly_fields = ('created_at',)


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    """Admin interface for EmailVerificationToken model."""

    list_display = ('user', 'created_at', 'expires_at', 'verified')
    list_filter = ('verified', 'created_at', 'expires_at')
    search_fields = ('user__email', 'token')
    readonly_fields = ('created_at',)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin interface for Role model."""

    list_display = ('name', 'display_name', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'display_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {'fields': ('name', 'display_name', 'description')}),
        (_('Permissions'), {'fields': ('permissions',)}),
        (_('Status'), {'fields': ('is_active',)}),
        (_('Timestamps'), {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin interface for UserRole model."""

    list_display = ('user', 'role', 'scope', 'granted_at', 'granted_by')
    list_filter = ('role', 'granted_at')
    search_fields = ('user__email', 'role__name', 'scope')
    readonly_fields = ('granted_at',)
    
    fieldsets = (
        (None, {'fields': ('user', 'role', 'scope')}),
        (_('Grant Info'), {'fields': ('granted_by', 'granted_at')}),
    )


@admin.register(TOTPDevice)
class TOTPDeviceAdmin(admin.ModelAdmin):
    """Admin interface for TOTPDevice model."""

    list_display = ('user', 'name', 'confirmed', 'created_at', 'last_used')
    list_filter = ('confirmed', 'created_at')
    search_fields = ('user__email', 'name')
    readonly_fields = ('created_at', 'last_used')


@admin.register(BackupCode)
class BackupCodeAdmin(admin.ModelAdmin):
    """Admin interface for BackupCode model."""

    list_display = ('user', 'used', 'created_at', 'used_at')
    list_filter = ('used', 'created_at')
    search_fields = ('user__email',)
    readonly_fields = ('created_at', 'used_at')


@admin.register(SMSDevice)
class SMSDeviceAdmin(admin.ModelAdmin):
    """Admin interface for SMSDevice model."""

    list_display = ('user', 'phone_number', 'confirmed', 'created_at', 'last_used')
    list_filter = ('confirmed', 'created_at')
    search_fields = ('user__email', 'phone_number')
    readonly_fields = ('created_at', 'last_used')


@admin.register(SMSVerificationCode)
class SMSVerificationCodeAdmin(admin.ModelAdmin):
    """Admin interface for SMSVerificationCode model."""

    list_display = ('user', 'phone_number', 'used', 'attempts', 'created_at', 'expires_at')
    list_filter = ('used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'phone_number')
    readonly_fields = ('created_at',)
