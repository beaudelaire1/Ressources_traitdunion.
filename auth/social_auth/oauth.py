"""OAuth2 authentication implementation.

This module provides the core OAuth2 authentication flow for social login
providers. It handles token exchange, user profile retrieval, and account linking.
"""

from __future__ import annotations

import secrets
from datetime import timedelta
from typing import Any
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone

from ..models import SocialAccount

User = get_user_model()


class OAuth2Client:
    """OAuth2 client for handling authentication flow.

    This class implements the OAuth2 authorization code flow for social
    authentication providers.

    Attributes:
        provider_name: Name of the OAuth provider
        client_id: OAuth2 client ID
        client_secret: OAuth2 client secret
        redirect_uri: Callback URL after authorization
        authorization_url: Provider's authorization endpoint
        token_url: Provider's token endpoint
        userinfo_url: Provider's user info endpoint
        scope: OAuth2 scope string
    """

    def __init__(
        self,
        provider_name: str,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        authorization_url: str,
        token_url: str,
        userinfo_url: str,
        scope: str,
    ) -> None:
        """Initialize OAuth2 client.

        Args:
            provider_name: Name of the OAuth provider
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            redirect_uri: Callback URL after authorization
            authorization_url: Provider's authorization endpoint
            token_url: Provider's token endpoint
            userinfo_url: Provider's user info endpoint
            scope: OAuth2 scope string

        Raises:
            ImproperlyConfigured: If required parameters are missing
        """
        if not all([client_id, client_secret]):
            raise ImproperlyConfigured(
                f'OAuth2 credentials not configured for {provider_name}'
            )

        self.provider_name = provider_name
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_url = authorization_url
        self.token_url = token_url
        self.userinfo_url = userinfo_url
        self.scope = scope

    def get_authorization_url(self, state: str) -> str:
        """Generate authorization URL for OAuth2 flow.

        Args:
            state: CSRF protection state token

        Returns:
            Complete authorization URL with parameters
        """
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': self.scope,
            'response_type': 'code',
            'state': state,
        }
        return f'{self.authorization_url}?{urlencode(params)}'

    def exchange_code_for_token(self, code: str) -> dict[str, Any]:
        """Exchange authorization code for access token.

        Args:
            code: Authorization code from provider

        Returns:
            Token response containing access_token, expires_in, etc.

        Raises:
            requests.HTTPError: If token exchange fails
        """
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': code,
            'redirect_uri': self.redirect_uri,
            'grant_type': 'authorization_code',
        }

        response = requests.post(
            self.token_url,
            data=data,
            headers={'Accept': 'application/json'},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def get_user_info(self, access_token: str) -> dict[str, Any]:
        """Retrieve user information from provider.

        Args:
            access_token: OAuth2 access token

        Returns:
            User profile data from provider

        Raises:
            requests.HTTPError: If user info retrieval fails
        """
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json',
        }

        response = requests.get(
            self.userinfo_url,
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    def refresh_access_token(self, refresh_token: str) -> dict[str, Any]:
        """Refresh expired access token.

        Args:
            refresh_token: OAuth2 refresh token

        Returns:
            New token response

        Raises:
            requests.HTTPError: If token refresh fails
        """
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': refresh_token,
            'grant_type': 'refresh_token',
        }

        response = requests.post(
            self.token_url,
            data=data,
            headers={'Accept': 'application/json'},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()


class OAuth2Handler:
    """Handler for OAuth2 authentication flow.

    This class manages the complete OAuth2 flow including state management,
    user creation/linking, and session handling.
    """

    def __init__(self, client: OAuth2Client) -> None:
        """Initialize OAuth2 handler.

        Args:
            client: OAuth2Client instance
        """
        self.client = client

    def initiate_login(self, request: HttpRequest) -> HttpResponse:
        """Initiate OAuth2 login flow.

        Args:
            request: HTTP request object

        Returns:
            Redirect response to provider's authorization URL
        """
        state = secrets.token_urlsafe(32)
        request.session[f'oauth2_state_{self.client.provider_name}'] = state

        # Store next URL for redirect after authentication
        next_url = request.GET.get('next', '')
        if next_url:
            request.session[f'oauth2_next_{self.client.provider_name}'] = next_url

        authorization_url = self.client.get_authorization_url(state)
        return redirect(authorization_url)

    def handle_callback(self, request: HttpRequest) -> HttpResponse:
        """Handle OAuth2 callback from provider.

        Args:
            request: HTTP request object with authorization code

        Returns:
            Redirect response after successful authentication

        Raises:
            ValueError: If state validation fails
        """
        # Validate state token
        state = request.GET.get('state')
        expected_state = request.session.pop(
            f'oauth2_state_{self.client.provider_name}', None
        )
        if not state or state != expected_state:
            raise ValueError('Invalid state parameter')

        # Exchange code for token
        code = request.GET.get('code')
        if not code:
            raise ValueError('No authorization code provided')

        token_data = self.client.exchange_code_for_token(code)
        access_token = token_data['access_token']
        refresh_token = token_data.get('refresh_token', '')
        expires_in = token_data.get('expires_in')

        # Get user info
        user_info = self.client.get_user_info(access_token)

        # Create or update user and social account
        user = self._get_or_create_user(user_info)
        self._update_social_account(
            user, user_info, access_token, refresh_token, expires_in
        )

        # Log user in
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')

        # Redirect to next URL or home
        next_url = request.session.pop(
            f'oauth2_next_{self.client.provider_name}', '/'
        )
        return redirect(next_url)

    def _get_or_create_user(self, user_info: dict[str, Any]) -> User:
        """Get existing user or create new one from OAuth data.

        Args:
            user_info: User information from OAuth provider

        Returns:
            User instance
        """
        provider_user_id = str(user_info['id'])
        email = user_info.get('email', '').lower()

        # Check if social account exists
        try:
            social_account = SocialAccount.objects.get(
                provider=self.client.provider_name,
                provider_user_id=provider_user_id
            )
            return social_account.user
        except SocialAccount.DoesNotExist:
            pass

        # Try to find user by email
        if email:
            try:
                user = User.objects.get(email=email)
                return user
            except User.DoesNotExist:
                pass

        # Create new user
        user = User.objects.create_user(
            email=email or f'{provider_user_id}@{self.client.provider_name}.local',
            first_name=user_info.get('given_name', ''),
            last_name=user_info.get('family_name', ''),
        )
        user.is_verified = True  # Email verified by OAuth provider
        user.save()

        return user

    def _update_social_account(
        self,
        user: User,
        user_info: dict[str, Any],
        access_token: str,
        refresh_token: str,
        expires_in: int | None,
    ) -> SocialAccount:
        """Create or update social account for user.

        Args:
            user: User instance
            user_info: User information from OAuth provider
            access_token: OAuth2 access token
            refresh_token: OAuth2 refresh token
            expires_in: Token expiration time in seconds

        Returns:
            SocialAccount instance
        """
        provider_user_id = str(user_info['id'])
        expires_at = None
        if expires_in:
            expires_at = timezone.now() + timedelta(seconds=expires_in)

        social_account, created = SocialAccount.objects.update_or_create(
            provider=self.client.provider_name,
            provider_user_id=provider_user_id,
            defaults={
                'user': user,
                'access_token': access_token,
                'refresh_token': refresh_token,
                'expires_at': expires_at,
                'extra_data': user_info,
            }
        )

        return social_account
