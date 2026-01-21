"""HTMX handling mixin for Django views.

This module provides mixins for handling HTMX requests with
automatic template selection and response handling.
"""

from typing import Any

from django.http import HttpResponse
from django.template.loader import render_to_string
from django.views.generic.base import ContextMixin


class HTMXResponseMixin(ContextMixin):
    """Mixin that returns different templates for HTMX requests.
    
    Automatically detects HTMX requests and uses a partial template
    instead of the full page template. Useful for building single-page
    applications with HTMX.
    
    Attributes:
        htmx_template_name: Template to use for HTMX requests (partial).
        htmx_template_suffix: Suffix to append to template name for HTMX.
    
    Example:
        class ArticleListView(HTMXResponseMixin, ListView):
            model = Article
            template_name = "articles/list.html"
            htmx_template_name = "articles/list_partial.html"
            
        # Regular request: renders articles/list.html
        # HTMX request: renders articles/list_partial.html
    """

    htmx_template_name: str | None = None
    htmx_template_suffix: str = "_partial"

    def is_htmx(self) -> bool:
        """Check if the current request is an HTMX request.
        
        Returns:
            True if the HX-Request header is present, False otherwise.
        """
        return self.request.headers.get("HX-Request") == "true"

    def get_template_names(self) -> list[str]:
        """Get the list of template names to use.
        
        For HTMX requests, returns the partial template name.
        For regular requests, returns the standard template name.
        
        Returns:
            List of template names to try.
        """
        if self.is_htmx():
            htmx_template = self.get_htmx_template_name()
            if htmx_template:
                return [htmx_template]
        
        # Fall back to default behavior
        return super().get_template_names()

    def get_htmx_template_name(self) -> str | None:
        """Get the template name for HTMX requests.
        
        If htmx_template_name is not set, generates one from the
        standard template name by inserting the suffix before the extension.
        
        Returns:
            Template name for HTMX requests or None.
        """
        if self.htmx_template_name:
            return self.htmx_template_name
            
        # Try to generate HTMX template name from standard template
        template_names = super().get_template_names()
        if template_names:
            template = template_names[0]
            if "." in template:
                name, ext = template.rsplit(".", 1)
                return f"{name}{self.htmx_template_suffix}.{ext}"
                
        return None

    def render_to_response(self, context: dict[str, Any], **response_kwargs) -> HttpResponse:
        """Render the response with proper HTMX handling.
        
        Args:
            context: Template context dictionary.
            **response_kwargs: Additional response arguments.
            
        Returns:
            HttpResponse with rendered template.
        """
        response = super().render_to_response(context, **response_kwargs)
        
        # Add HTMX-specific headers if needed
        if self.is_htmx():
            self.add_htmx_headers(response)
            
        return response

    def add_htmx_headers(self, response: HttpResponse) -> None:
        """Add HTMX-specific headers to the response.
        
        Can be overridden to add custom HTMX headers like HX-Trigger,
        HX-Redirect, etc.
        
        Args:
            response: The HttpResponse object to modify.
        """
        pass


class HTMXFragmentMixin:
    """Mixin for rendering specific HTML fragments for HTMX requests.
    
    Allows views to render only specific parts of a template as fragments
    for HTMX requests, reducing bandwidth and improving performance.
    
    Example:
        class ArticleDetailView(HTMXFragmentMixin, DetailView):
            model = Article
            template_name = "articles/detail.html"
            
            def get_htmx_fragment(self):
                if self.request.GET.get('fragment') == 'comments':
                    return 'articles/fragments/comments.html'
                return None
    """

    def get_htmx_fragment(self) -> str | None:
        """Get the fragment template name for HTMX requests.
        
        Override this method to return different fragments based on
        request parameters or other conditions.
        
        Returns:
            Fragment template name or None for full template.
        """
        return None

    def render_to_response(self, context: dict[str, Any], **response_kwargs) -> HttpResponse:
        """Render response, using fragment if specified for HTMX.
        
        Args:
            context: Template context dictionary.
            **response_kwargs: Additional response arguments.
            
        Returns:
            HttpResponse with rendered template or fragment.
        """
        is_htmx = self.request.headers.get("HX-Request") == "true"
        
        if is_htmx:
            fragment = self.get_htmx_fragment()
            if fragment:
                html = render_to_string(fragment, context, request=self.request)
                return HttpResponse(html)
                
        return super().render_to_response(context, **response_kwargs)
