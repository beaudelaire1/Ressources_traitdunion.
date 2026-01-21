"""Authentication views for user registration, login, and password management.

This module provides Django views for handling authentication workflows including
user registration, login, logout, password reset, and email verification.
"""

from __future__ import annotations

import secrets
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views import View
from django.views.generic import FormView, TemplateView

from .forms import (
    PasswordResetConfirmForm,
    PasswordResetRequestForm,
    UserLoginForm,
    UserProfileForm,
    UserRegistrationForm,
)
from .models import EmailVerificationToken, PasswordResetToken, User


class RegisterView(FormView):
    """View for user registration.

    Handles user registration with email verification. Creates a new user
    account and sends a verification email.
    """

    template_name = 'auth/register.html'
    form_class = UserRegistrationForm
    success_url = reverse_lazy('auth:registration_complete')

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Redirect authenticated users to home page.

        Args:
            request: HTTP request object
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            HTTP response
        """
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form: UserRegistrationForm) -> HttpResponse:
        """Handle valid form submission.

        Args:
            form: Valid registration form

        Returns:
            HTTP response redirecting to success page
        """
        user = form.save(commit=False)
        user.is_active = True
        user.is_verified = False
        user.save()

        # Send verification email
        self._send_verification_email(user)

        messages.success(
            self.request,
            _('Registration successful! Please check your email to verify your account.')
        )
        return super().form_valid(form)

    def _send_verification_email(self, user: User) -> None:
        """Send email verification link to user.

        Args:
            user: User instance to send verification email to
        """
        token = secrets.token_urlsafe(32)
        expires_at = timezone.now() + timedelta(hours=24)

        EmailVerificationToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )

        verification_url = self.request.build_absolute_uri(
            reverse('auth:verify_email', kwargs={'token': token})
        )

        context = {
            'user': user,
            'verification_url': verification_url,
        }

        subject = _('Verify your email address')
        message = render_to_string('auth/emails/verification_email.txt', context)
        html_message = render_to_string('auth/emails/verification_email.html', context)

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )


class LoginView(FormView):
    """View for user login.

    Handles user authentication and login with optional "remember me" functionality.
    """

    template_name = 'auth/login.html'
    form_class = UserLoginForm
    success_url = reverse_lazy('home')

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Redirect authenticated users to home page.

        Args:
            request: HTTP request object
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            HTTP response
        """
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self) -> dict[str, Any]:
        """Get keyword arguments for form instantiation.

        Returns:
            Form keyword arguments including request
        """
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def form_valid(self, form: UserLoginForm) -> HttpResponse:
        """Handle valid form submission.

        Args:
            form: Valid login form

        Returns:
            HTTP response redirecting to next page or home
        """
        user = form.get_user()
        if user is None:
            return self.form_invalid(form)

        login(self.request, user)

        # Handle "remember me" functionality
        if not form.cleaned_data.get('remember_me'):
            self.request.session.set_expiry(0)

        messages.success(self.request, _('Welcome back, %(name)s!') % {'name': user.get_short_name()})

        # Redirect to next page or home
        next_url = self.request.GET.get('next') or self.success_url
        return redirect(next_url)


@login_required
def logout_view(request: HttpRequest) -> HttpResponse:
    """Log out the current user.

    Args:
        request: HTTP request object

    Returns:
        HTTP response redirecting to login page
    """
    logout(request)
    messages.info(request, _('You have been logged out successfully.'))
    return redirect('auth:login')


class PasswordResetRequestView(FormView):
    """View for requesting a password reset.

    Handles password reset requests by sending a reset link to the user's email.
    """

    template_name = 'auth/password_reset_request.html'
    form_class = PasswordResetRequestForm
    success_url = reverse_lazy('auth:password_reset_sent')

    def form_valid(self, form: PasswordResetRequestForm) -> HttpResponse:
        """Handle valid form submission.

        Args:
            form: Valid password reset request form

        Returns:
            HTTP response redirecting to success page
        """
        user = form.get_user()
        self._send_reset_email(user)

        messages.success(
            self.request,
            _('Password reset instructions have been sent to your email.')
        )
        return super().form_valid(form)

    def _send_reset_email(self, user: User) -> None:
        """Send password reset link to user.

        Args:
            user: User instance to send reset email to
        """
        token = secrets.token_urlsafe(32)
        expires_at = timezone.now() + timedelta(hours=1)

        PasswordResetToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )

        reset_url = self.request.build_absolute_uri(
            reverse('auth:password_reset_confirm', kwargs={'token': token})
        )

        context = {
            'user': user,
            'reset_url': reset_url,
        }

        subject = _('Reset your password')
        message = render_to_string('auth/emails/password_reset_email.txt', context)
        html_message = render_to_string('auth/emails/password_reset_email.html', context)

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )


class PasswordResetConfirmView(FormView):
    """View for confirming password reset.

    Handles password reset confirmation with the token from the email.
    """

    template_name = 'auth/password_reset_confirm.html'
    form_class = PasswordResetConfirmForm
    success_url = reverse_lazy('auth:password_reset_complete')

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Validate the reset token before processing.

        Args:
            request: HTTP request object
            *args: Additional positional arguments
            **kwargs: Additional keyword arguments

        Returns:
            HTTP response
        """
        token = kwargs.get('token')
        self.token_obj = get_object_or_404(PasswordResetToken, token=token)

        if not self.token_obj.is_valid():
            messages.error(request, _('This password reset link is invalid or has expired.'))
            return redirect('auth:password_reset_request')

        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self) -> dict[str, Any]:
        """Get keyword arguments for form instantiation.

        Returns:
            Form keyword arguments including user
        """
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.token_obj.user
        return kwargs

    def form_valid(self, form: PasswordResetConfirmForm) -> HttpResponse:
        """Handle valid form submission.

        Args:
            form: Valid password reset confirm form

        Returns:
            HTTP response redirecting to success page
        """
        form.save()
        self.token_obj.used = True
        self.token_obj.save()

        messages.success(
            self.request,
            _('Your password has been reset successfully. You can now log in.')
        )
        return super().form_valid(form)


class VerifyEmailView(View):
    """View for verifying email address.

    Handles email verification using the token from the verification email.
    """

    def get(self, request: HttpRequest, token: str) -> HttpResponse:
        """Handle email verification.

        Args:
            request: HTTP request object
            token: Email verification token

        Returns:
            HTTP response with verification result
        """
        token_obj = get_object_or_404(EmailVerificationToken, token=token)

        if not token_obj.is_valid():
            messages.error(request, _('This verification link is invalid or has expired.'))
            return redirect('auth:login')

        user = token_obj.user
        user.is_verified = True
        user.save()

        token_obj.verified = True
        token_obj.save()

        messages.success(
            request,
            _('Your email has been verified successfully! You can now log in.')
        )
        return redirect('auth:login')


class ProfileView(LoginRequiredMixin, TemplateView):
    """View for displaying user profile.

    Displays the current user's profile information.
    """

    template_name = 'auth/profile.html'
    login_url = reverse_lazy('auth:login')

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        """Get context data for template.

        Args:
            **kwargs: Additional keyword arguments

        Returns:
            Context dictionary
        """
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        return context


class ProfileEditView(LoginRequiredMixin, FormView):
    """View for editing user profile.

    Handles profile information updates for the current user.
    """

    template_name = 'auth/profile_edit.html'
    form_class = UserProfileForm
    success_url = reverse_lazy('auth:profile')
    login_url = reverse_lazy('auth:login')

    def get_form_kwargs(self) -> dict[str, Any]:
        """Get keyword arguments for form instantiation.

        Returns:
            Form keyword arguments including user instance
        """
        kwargs = super().get_form_kwargs()
        kwargs['instance'] = self.request.user
        return kwargs

    def form_valid(self, form: UserProfileForm) -> HttpResponse:
        """Handle valid form submission.

        Args:
            form: Valid profile form

        Returns:
            HTTP response redirecting to profile page
        """
        form.save()
        messages.success(self.request, _('Your profile has been updated successfully.'))
        return super().form_valid(form)


# Template views for completion pages
class RegistrationCompleteView(TemplateView):
    """View for registration completion page."""
    template_name = 'auth/registration_complete.html'


class PasswordResetSentView(TemplateView):
    """View for password reset sent page."""
    template_name = 'auth/password_reset_sent.html'


class PasswordResetCompleteView(TemplateView):
    """View for password reset complete page."""
    template_name = 'auth/password_reset_complete.html'
