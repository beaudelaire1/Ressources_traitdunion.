"""Custom decorators for Django views and functions.

This module provides decorators for common view patterns including
AJAX/HTMX handling, permission checking, and rate limiting.
"""

import time
from collections import defaultdict
from functools import wraps
from typing import Any, Callable

from django.contrib.auth.decorators import user_passes_test
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods


def ajax_required(view_func: Callable) -> Callable:
    """Decorator that requires the request to be AJAX.
    
    Returns 403 Forbidden if the request is not AJAX.
    
    Args:
        view_func: The view function to decorate.
        
    Returns:
        Decorated view function.
        
    Example:
        @ajax_required
        def load_more_articles(request):
            articles = Article.objects.all()[:10]
            return JsonResponse({'articles': list(articles.values())})
    """
    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        is_ajax = (
            request.headers.get("X-Requested-With") == "XMLHttpRequest"
            or getattr(request, "is_ajax", lambda: False)()
        )
        if not is_ajax:
            return HttpResponseForbidden("This endpoint only accepts AJAX requests.")
        return view_func(request, *args, **kwargs)
    return wrapper


def htmx_required(view_func: Callable) -> Callable:
    """Decorator that requires the request to be from HTMX.
    
    Returns 403 Forbidden if the request is not from HTMX.
    
    Args:
        view_func: The view function to decorate.
        
    Returns:
        Decorated view function.
        
    Example:
        @htmx_required
        def article_partial(request, pk):
            article = get_object_or_404(Article, pk=pk)
            return render(request, 'article_partial.html', {'article': article})
    """
    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if request.headers.get("HX-Request") != "true":
            return HttpResponseForbidden("This endpoint only accepts HTMX requests.")
        return view_func(request, *args, **kwargs)
    return wrapper


def anonymous_required(redirect_to: str = "/") -> Callable:
    """Decorator that requires the user to be anonymous (not authenticated).
    
    Redirects authenticated users to a specified URL.
    
    Args:
        redirect_to: URL to redirect authenticated users to.
        
    Returns:
        Decorator function.
        
    Example:
        @anonymous_required(redirect_to='dashboard')
        def register(request):
            # Only anonymous users can access registration
            pass
    """
    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            if request.user.is_authenticated:
                # Handle named URLs
                if not redirect_to.startswith("/"):
                    url = reverse(redirect_to)
                else:
                    url = redirect_to
                return redirect(url)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def object_permission_required(
    permission: str,
    get_object: Callable,
    accept_global: bool = False,
) -> Callable:
    """Decorator for object-level permission checking.
    
    Checks if the user has permission for a specific object.
    
    Args:
        permission: Permission string to check (e.g., 'articles.change_article').
        get_object: Function that takes (request, *args, **kwargs) and returns the object.
        accept_global: Whether to accept global permissions if object permission fails.
        
    Returns:
        Decorator function.
        
    Example:
        def get_article(request, article_id):
            return get_object_or_404(Article, pk=article_id)
        
        @object_permission_required('articles.change_article', get_article)
        def edit_article(request, article_id):
            article = get_article(request, article_id)
            # User has permission to edit this article
            pass
    """
    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            obj = get_object(request, *args, **kwargs)
            
            # Check if user has permission for this object
            has_perm = False
            
            if hasattr(request.user, "has_perm"):
                if accept_global and request.user.has_perm(permission):
                    has_perm = True
                elif hasattr(request.user, "has_perm") and callable(getattr(request.user.has_perm, "__call__")):
                    # Try object-level permission
                    try:
                        has_perm = request.user.has_perm(permission, obj)
                    except TypeError:
                        # Backend doesn't support object permissions
                        has_perm = request.user.has_perm(permission)
                        
            if not has_perm:
                raise PermissionDenied(f"You don't have {permission} permission for this object.")
                
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def rate_limit(
    key: str = "default",
    rate: int = 60,
    period: int = 60,
    block: bool = True,
) -> Callable:
    """Decorator for rate limiting views.
    
    Limits the number of requests per time period using Django cache.
    
    Args:
        key: Cache key prefix for rate limiting.
        rate: Number of allowed requests.
        period: Time period in seconds.
        block: Whether to block requests that exceed the limit.
        
    Returns:
        Decorator function.
        
    Example:
        @rate_limit(key='api', rate=100, period=60)
        def api_endpoint(request):
            # Limited to 100 requests per minute
            return JsonResponse({'status': 'ok'})
    """
    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            # Build cache key from user/IP
            if request.user.is_authenticated:
                identifier = f"user_{request.user.pk}"
            else:
                identifier = request.META.get("REMOTE_ADDR", "unknown")
                
            cache_key = f"rate_limit_{key}_{identifier}"
            
            # Get current request count
            request_data = cache.get(cache_key, {"count": 0, "reset_time": time.time() + period})
            
            # Reset counter if period has elapsed
            if time.time() >= request_data["reset_time"]:
                request_data = {"count": 0, "reset_time": time.time() + period}
                
            # Increment counter
            request_data["count"] += 1
            cache.set(cache_key, request_data, period)
            
            # Check if limit exceeded
            if request_data["count"] > rate:
                if block:
                    reset_in = int(request_data["reset_time"] - time.time())
                    return JsonResponse(
                        {
                            "error": "Rate limit exceeded",
                            "detail": f"Try again in {reset_in} seconds",
                        },
                        status=429,
                    )
                    
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_http_methods_or_ajax(methods: list[str]) -> Callable:
    """Decorator that requires specific HTTP methods or AJAX.
    
    Similar to Django's require_http_methods but also allows AJAX POST
    even when only GET is listed (useful for AJAX forms).
    
    Args:
        methods: List of allowed HTTP methods.
        
    Returns:
        Decorator function.
        
    Example:
        @require_http_methods_or_ajax(['GET'])
        def article_list(request):
            # Allows GET requests and AJAX POST requests
            if request.method == 'POST':
                # Handle AJAX filtering
                pass
            return render(request, 'articles.html')
    """
    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            is_ajax = (
                request.headers.get("X-Requested-With") == "XMLHttpRequest"
                or getattr(request, "is_ajax", lambda: False)()
            )
            
            if request.method in methods or (is_ajax and request.method == "POST"):
                return view_func(request, *args, **kwargs)
                
            # Use Django's decorator for proper error handling
            return require_http_methods(methods)(view_func)(request, *args, **kwargs)
        return wrapper
    return decorator
