"""Custom middleware for Django applications.

This module provides middleware for request/response processing,
including timing, logging, security headers, and user activity tracking.
"""

import logging
import time
from typing import Callable

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.http import HttpRequest, HttpResponse
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)
User = get_user_model()


class RequestTimingMiddleware:
    """Middleware that tracks request processing time.
    
    Adds timing information to the response headers and optionally logs
    slow requests for performance monitoring.
    
    Attributes:
        get_response: The next middleware or view in the chain.
        slow_request_threshold: Time in seconds to consider a request slow.
    
    Example:
        # In settings.py
        MIDDLEWARE = [
            ...
            'core.middleware.RequestTimingMiddleware',
            ...
        ]
        
        # Response will include X-Request-Time header
    """

    def __init__(self, get_response: Callable):
        """Initialize the middleware.
        
        Args:
            get_response: The next middleware or view callable.
        """
        self.get_response = get_response
        self.slow_request_threshold = getattr(
            settings, "SLOW_REQUEST_THRESHOLD", 1.0
        )

    def __call__(self, request: HttpRequest) -> HttpResponse:
        """Process the request and track timing.
        
        Args:
            request: The HTTP request object.
            
        Returns:
            HttpResponse with timing information in headers.
        """
        start_time = time.time()
        
        # Process request
        response = self.get_response(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Add timing header
        response["X-Request-Time"] = f"{duration:.3f}s"
        
        # Log slow requests
        if duration > self.slow_request_threshold:
            logger.warning(
                f"Slow request: {request.method} {request.path} "
                f"took {duration:.3f}s"
            )
            
        return response


class SecurityHeadersMiddleware:
    """Middleware that adds security headers to responses.
    
    Adds various security headers to protect against common attacks.
    Headers can be configured via Django settings.
    
    Example:
        # In settings.py
        MIDDLEWARE = [
            ...
            'core.middleware.SecurityHeadersMiddleware',
            ...
        ]
        
        SECURITY_HEADERS = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
        }
    """

    def __init__(self, get_response: Callable):
        """Initialize the middleware.
        
        Args:
            get_response: The next middleware or view callable.
        """
        self.get_response = get_response
        self.headers = getattr(settings, "SECURITY_HEADERS", {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "SAMEORIGIN",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        })

    def __call__(self, request: HttpRequest) -> HttpResponse:
        """Process the request and add security headers.
        
        Args:
            request: The HTTP request object.
            
        Returns:
            HttpResponse with security headers added.
        """
        response = self.get_response(request)
        
        # Add security headers
        for header, value in self.headers.items():
            if header not in response:
                response[header] = value
                
        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """Middleware that logs all requests and responses.
    
    Logs request details including method, path, user, and response status.
    Useful for debugging and audit trails.
    
    Example:
        # In settings.py
        MIDDLEWARE = [
            ...
            'core.middleware.RequestLoggingMiddleware',
            ...
        ]
        
        # Configure logging
        LOGGING = {
            'loggers': {
                'core.middleware': {
                    'level': 'INFO',
                    'handlers': ['console'],
                },
            },
        }
    """

    def process_request(self, request: HttpRequest) -> None:
        """Log the incoming request.
        
        Args:
            request: The HTTP request object.
        """
        user = "anonymous"
        if request.user.is_authenticated:
            user = str(request.user)
            
        logger.info(
            f"Request: {request.method} {request.path} "
            f"by {user} from {request.META.get('REMOTE_ADDR')}"
        )

    def process_response(
        self, request: HttpRequest, response: HttpResponse
    ) -> HttpResponse:
        """Log the response.
        
        Args:
            request: The HTTP request object.
            response: The HTTP response object.
            
        Returns:
            The response object unchanged.
        """
        logger.info(
            f"Response: {request.method} {request.path} "
            f"returned {response.status_code}"
        )
        return response


class UserActivityMiddleware:
    """Middleware that tracks user activity and last seen time.
    
    Updates the user's last_activity timestamp on each request.
    Useful for tracking active users and sessions.
    
    Attributes:
        get_response: The next middleware or view in the chain.
        update_interval: Minimum seconds between activity updates.
    
    Example:
        # In settings.py
        MIDDLEWARE = [
            ...
            'core.middleware.UserActivityMiddleware',
            ...
        ]
        
        USER_ACTIVITY_UPDATE_INTERVAL = 300  # Update every 5 minutes
    """

    def __init__(self, get_response: Callable):
        """Initialize the middleware.
        
        Args:
            get_response: The next middleware or view callable.
        """
        self.get_response = get_response
        self.update_interval = getattr(
            settings, "USER_ACTIVITY_UPDATE_INTERVAL", 300
        )

    def __call__(self, request: HttpRequest) -> HttpResponse:
        """Process the request and update user activity.
        
        Args:
            request: The HTTP request object.
            
        Returns:
            HttpResponse from the view.
        """
        response = self.get_response(request)
        
        # Update last activity for authenticated users
        if request.user.is_authenticated:
            self.update_user_activity(request.user)
            
        return response

    def update_user_activity(self, user: User) -> None:
        """Update the user's last activity timestamp.
        
        Uses cache to prevent database writes on every request.
        
        Args:
            user: The authenticated user object.
        """
        cache_key = f"user_activity_{user.pk}"
        last_update = cache.get(cache_key)
        
        now = timezone.now()
        
        # Only update if interval has passed
        if last_update is None or (now - last_update).total_seconds() > self.update_interval:
            # Update in cache
            cache.set(cache_key, now, self.update_interval * 2)
            
            # Update database if user model has last_activity field
            if hasattr(user, "last_activity"):
                User.objects.filter(pk=user.pk).update(last_activity=now)
