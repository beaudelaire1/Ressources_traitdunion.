"""OAuth2 provider configurations for Google, Facebook, and LinkedIn.

This module contains provider-specific configurations and views for
OAuth2 authentication.
"""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.urls import reverse
from django.views import View

from .oauth import OAuth2Client, OAuth2Handler


class GoogleOAuth2Provider:
    """Google OAuth2 provider configuration.

    OAuth2 provider for Google authentication using Google Identity Platform.
    """

    PROVIDER_NAME = 'google'
    AUTHORIZATION_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
    TOKEN_URL = 'https://oauth2.googleapis.com/token'
    USERINFO_URL = 'https://www.googleapis.com/oauth2/v3/userinfo'
    SCOPE = 'openid email profile'

    @classmethod
    def get_client(cls, request: HttpRequest) -> OAuth2Client:
        """Get configured OAuth2Client for Google.

        Args:
            request: HTTP request object

        Returns:
            Configured OAuth2Client instance
        """
        redirect_uri = request.build_absolute_uri(
            reverse('auth:social_callback', kwargs={'provider': cls.PROVIDER_NAME})
        )

        return OAuth2Client(
            provider_name=cls.PROVIDER_NAME,
            client_id=getattr(settings, 'GOOGLE_OAUTH2_CLIENT_ID', ''),
            client_secret=getattr(settings, 'GOOGLE_OAUTH2_CLIENT_SECRET', ''),
            redirect_uri=redirect_uri,
            authorization_url=cls.AUTHORIZATION_URL,
            token_url=cls.TOKEN_URL,
            userinfo_url=cls.USERINFO_URL,
            scope=cls.SCOPE,
        )


class FacebookOAuth2Provider:
    """Facebook OAuth2 provider configuration.

    OAuth2 provider for Facebook authentication using Facebook Login.
    """

    PROVIDER_NAME = 'facebook'
    AUTHORIZATION_URL = 'https://www.facebook.com/v18.0/dialog/oauth'
    TOKEN_URL = 'https://graph.facebook.com/v18.0/oauth/access_token'
    USERINFO_URL = 'https://graph.facebook.com/v18.0/me'
    SCOPE = 'email public_profile'

    @classmethod
    def get_client(cls, request: HttpRequest) -> OAuth2Client:
        """Get configured OAuth2Client for Facebook.

        Args:
            request: HTTP request object

        Returns:
            Configured OAuth2Client instance
        """
        redirect_uri = request.build_absolute_uri(
            reverse('auth:social_callback', kwargs={'provider': cls.PROVIDER_NAME})
        )

        # Facebook requires fields parameter for user info
        userinfo_url = f'{cls.USERINFO_URL}?fields=id,email,first_name,last_name,picture'

        return OAuth2Client(
            provider_name=cls.PROVIDER_NAME,
            client_id=getattr(settings, 'FACEBOOK_OAUTH2_CLIENT_ID', ''),
            client_secret=getattr(settings, 'FACEBOOK_OAUTH2_CLIENT_SECRET', ''),
            redirect_uri=redirect_uri,
            authorization_url=cls.AUTHORIZATION_URL,
            token_url=cls.TOKEN_URL,
            userinfo_url=userinfo_url,
            scope=cls.SCOPE,
        )


class LinkedInOAuth2Provider:
    """LinkedIn OAuth2 provider configuration.

    OAuth2 provider for LinkedIn authentication using LinkedIn Sign In.
    """

    PROVIDER_NAME = 'linkedin'
    AUTHORIZATION_URL = 'https://www.linkedin.com/oauth/v2/authorization'
    TOKEN_URL = 'https://www.linkedin.com/oauth/v2/accessToken'
    USERINFO_URL = 'https://api.linkedin.com/v2/userinfo'
    SCOPE = 'openid profile email'

    @classmethod
    def get_client(cls, request: HttpRequest) -> OAuth2Client:
        """Get configured OAuth2Client for LinkedIn.

        Args:
            request: HTTP request object

        Returns:
            Configured OAuth2Client instance
        """
        redirect_uri = request.build_absolute_uri(
            reverse('auth:social_callback', kwargs={'provider': cls.PROVIDER_NAME})
        )

        return OAuth2Client(
            provider_name=cls.PROVIDER_NAME,
            client_id=getattr(settings, 'LINKEDIN_OAUTH2_CLIENT_ID', ''),
            client_secret=getattr(settings, 'LINKEDIN_OAUTH2_CLIENT_SECRET', ''),
            redirect_uri=redirect_uri,
            authorization_url=cls.AUTHORIZATION_URL,
            token_url=cls.TOKEN_URL,
            userinfo_url=cls.USERINFO_URL,
            scope=cls.SCOPE,
        )


# Provider registry
OAUTH2_PROVIDERS = {
    'google': GoogleOAuth2Provider,
    'facebook': FacebookOAuth2Provider,
    'linkedin': LinkedInOAuth2Provider,
}


class SocialLoginView(View):
    """View for initiating social authentication.

    Redirects user to the OAuth2 provider's authorization page.
    """

    def get(self, request: HttpRequest, provider: str) -> HttpResponse:
        """Handle social login request.

        Args:
            request: HTTP request object
            provider: OAuth provider name (google, facebook, linkedin)

        Returns:
            Redirect response to provider's authorization URL

        Raises:
            ValueError: If provider is not supported
        """
        provider_class = OAUTH2_PROVIDERS.get(provider)
        if not provider_class:
            raise ValueError(f'Unsupported OAuth provider: {provider}')

        client = provider_class.get_client(request)
        handler = OAuth2Handler(client)
        return handler.initiate_login(request)


class SocialCallbackView(View):
    """View for handling OAuth2 callback from provider.

    Completes the OAuth2 flow by exchanging code for token and
    creating/updating user account.
    """

    def get(self, request: HttpRequest, provider: str) -> HttpResponse:
        """Handle OAuth2 callback.

        Args:
            request: HTTP request object with authorization code
            provider: OAuth provider name (google, facebook, linkedin)

        Returns:
            Redirect response after successful authentication

        Raises:
            ValueError: If provider is not supported or callback fails
        """
        provider_class = OAUTH2_PROVIDERS.get(provider)
        if not provider_class:
            raise ValueError(f'Unsupported OAuth provider: {provider}')

        client = provider_class.get_client(request)
        handler = OAuth2Handler(client)
        return handler.handle_callback(request)


class SocialDisconnectView(View):
    """View for disconnecting social account.

    Removes the link between user account and social provider.
    """

    def post(self, request: HttpRequest, provider: str) -> HttpResponse:
        """Handle social account disconnection.

        Args:
            request: HTTP request object
            provider: OAuth provider name (google, facebook, linkedin)

        Returns:
            Redirect response after disconnection

        Raises:
            ValueError: If user is not authenticated
        """
        if not request.user.is_authenticated:
            raise ValueError('User must be authenticated')

        from ..models import SocialAccount

        SocialAccount.objects.filter(
            user=request.user,
            provider=provider
        ).delete()

        from django.contrib import messages
        from django.shortcuts import redirect
        from django.utils.translation import gettext_lazy as _

        messages.success(
            request,
            _('Your %(provider)s account has been disconnected.') % {'provider': provider}
        )
        return redirect('auth:profile')
