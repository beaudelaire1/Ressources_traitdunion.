"""Authentication forms for user registration, login, and password management.

This module provides Django forms for various authentication workflows including
user registration, login, password reset, and email verification.
"""

from __future__ import annotations

from typing import Any

from django import forms
from django.contrib.auth import authenticate, password_validation
from django.contrib.auth.forms import UserCreationForm as DjangoUserCreationForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import User


class UserRegistrationForm(DjangoUserCreationForm):
    """Form for registering new users with email-based authentication.

    Attributes:
        email: User's email address
        first_name: User's first name (optional)
        last_name: User's last name (optional)
        password1: Password field
        password2: Password confirmation field
    """

    email = forms.EmailField(
        label=_('Email address'),
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': _('Email address'),
            'autocomplete': 'email',
        }),
        help_text=_('Required. Enter a valid email address.')
    )
    first_name = forms.CharField(
        label=_('First name'),
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('First name'),
            'autocomplete': 'given-name',
        })
    )
    last_name = forms.CharField(
        label=_('Last name'),
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Last name'),
            'autocomplete': 'family-name',
        })
    )
    password1 = forms.CharField(
        label=_('Password'),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('Password'),
            'autocomplete': 'new-password',
        }),
        help_text=password_validation.password_validators_help_text_html()
    )
    password2 = forms.CharField(
        label=_('Password confirmation'),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('Confirm password'),
            'autocomplete': 'new-password',
        }),
        help_text=_('Enter the same password as before, for verification.')
    )

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password1', 'password2')

    def clean_email(self) -> str:
        """Validate that the email is unique.

        Returns:
            Cleaned email address

        Raises:
            ValidationError: If email already exists
        """
        email = self.cleaned_data.get('email', '').lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError(
                _('A user with that email already exists.'),
                code='duplicate_email'
            )
        return email

    def save(self, commit: bool = True) -> User:
        """Save the user instance.

        Args:
            commit: Whether to save to database

        Returns:
            User instance
        """
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].lower()
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    """Form for user login with email and password.

    Attributes:
        email: User's email address
        password: User's password
        remember_me: Whether to remember the user's session
    """

    email = forms.EmailField(
        label=_('Email address'),
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': _('Email address'),
            'autocomplete': 'email',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label=_('Password'),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('Password'),
            'autocomplete': 'current-password',
        })
    )
    remember_me = forms.BooleanField(
        label=_('Remember me'),
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
        })
    )

    def __init__(self, request: Any = None, *args: Any, **kwargs: Any) -> None:
        """Initialize the form.

        Args:
            request: HTTP request object
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments
        """
        self.request = request
        self.user_cache: User | None = None
        super().__init__(*args, **kwargs)

    def clean(self) -> dict[str, Any]:
        """Validate the email and password.

        Returns:
            Cleaned form data

        Raises:
            ValidationError: If credentials are invalid
        """
        email = self.cleaned_data.get('email', '').lower()
        password = self.cleaned_data.get('password')

        if email and password:
            self.user_cache = authenticate(
                self.request,
                username=email,
                password=password
            )
            if self.user_cache is None:
                raise ValidationError(
                    _('Please enter a correct email and password. Note that both fields may be case-sensitive.'),
                    code='invalid_login'
                )
            if not self.user_cache.is_active:
                raise ValidationError(
                    _('This account is inactive.'),
                    code='inactive'
                )

        return self.cleaned_data

    def get_user(self) -> User | None:
        """Get the authenticated user.

        Returns:
            Authenticated User instance or None
        """
        return self.user_cache


class PasswordResetRequestForm(forms.Form):
    """Form for requesting a password reset.

    Attributes:
        email: User's email address
    """

    email = forms.EmailField(
        label=_('Email address'),
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': _('Email address'),
            'autocomplete': 'email',
            'autofocus': True,
        })
    )

    def clean_email(self) -> str:
        """Validate that the email exists.

        Returns:
            Cleaned email address

        Raises:
            ValidationError: If email doesn't exist
        """
        email = self.cleaned_data.get('email', '').lower()
        if not User.objects.filter(email=email, is_active=True).exists():
            raise ValidationError(
                _('No active account found with that email address.'),
                code='invalid_email'
            )
        return email

    def get_user(self) -> User:
        """Get the user associated with the email.

        Returns:
            User instance
        """
        email = self.cleaned_data['email']
        return User.objects.get(email=email, is_active=True)


class PasswordResetConfirmForm(forms.Form):
    """Form for confirming password reset with new password.

    Attributes:
        password1: New password
        password2: Password confirmation
    """

    password1 = forms.CharField(
        label=_('New password'),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('New password'),
            'autocomplete': 'new-password',
        }),
        help_text=password_validation.password_validators_help_text_html()
    )
    password2 = forms.CharField(
        label=_('New password confirmation'),
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': _('Confirm new password'),
            'autocomplete': 'new-password',
        })
    )

    def __init__(self, user: User, *args: Any, **kwargs: Any) -> None:
        """Initialize the form with a user.

        Args:
            user: User instance to reset password for
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments
        """
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password2(self) -> str:
        """Validate that the two passwords match.

        Returns:
            Cleaned password

        Raises:
            ValidationError: If passwords don't match
        """
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError(
                _("The two password fields didn't match."),
                code='password_mismatch'
            )
        password_validation.validate_password(password2, self.user)
        return password2

    def save(self, commit: bool = True) -> User:
        """Save the new password.

        Args:
            commit: Whether to save to database

        Returns:
            User instance with updated password
        """
        password = self.cleaned_data['password1']
        self.user.set_password(password)
        if commit:
            self.user.save()
        return self.user


class UserProfileForm(forms.ModelForm):
    """Form for updating user profile information.

    Attributes:
        first_name: User's first name
        last_name: User's last name
        phone_number: User's phone number
    """

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone_number')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('First name'),
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Last name'),
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Phone number'),
            }),
        }


class TwoFactorEnableForm(forms.Form):
    """Form for enabling two-factor authentication.

    Attributes:
        verification_code: TOTP verification code
    """

    verification_code = forms.CharField(
        label=_('Verification code'),
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('6-digit code'),
            'autocomplete': 'off',
            'pattern': '[0-9]{6}',
        }),
        help_text=_('Enter the 6-digit code from your authenticator app.')
    )

    def clean_verification_code(self) -> str:
        """Validate the verification code format.

        Returns:
            Cleaned verification code

        Raises:
            ValidationError: If code format is invalid
        """
        code = self.cleaned_data.get('verification_code', '')
        if not code.isdigit():
            raise ValidationError(
                _('Verification code must contain only digits.'),
                code='invalid_code'
            )
        return code
