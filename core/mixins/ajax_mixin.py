"""AJAX handling mixin for Django views.

This module provides a mixin for handling AJAX form submissions
with proper JSON responses and error handling.
"""

from typing import Any

from django.http import JsonResponse
from django.views.generic.edit import FormMixin


class AjaxFormMixin(FormMixin):
    """Mixin for handling AJAX form submissions.
    
    Automatically detects AJAX requests and returns JSON responses
    with form validation results and success/error messages.
    
    Attributes:
        ajax_success_message: Message to return on successful form submission.
        ajax_error_message: Message to return on form validation errors.
    
    Example:
        class ArticleCreateView(AjaxFormMixin, CreateView):
            model = Article
            form_class = ArticleForm
            ajax_success_message = "Article created successfully!"
            
            def get_ajax_success_data(self, form):
                data = super().get_ajax_success_data(form)
                data['article_id'] = self.object.id
                return data
    """

    ajax_success_message: str = "Operation completed successfully"
    ajax_error_message: str = "Please correct the errors below"

    def is_ajax(self) -> bool:
        """Check if the current request is an AJAX request.
        
        Checks both the X-Requested-With header and Django's is_ajax() method
        for backwards compatibility.
        
        Returns:
            True if the request is AJAX, False otherwise.
        """
        return (
            self.request.headers.get("X-Requested-With") == "XMLHttpRequest"
            or getattr(self.request, "is_ajax", lambda: False)()
        )

    def form_valid(self, form) -> JsonResponse:
        """Handle valid form submission.
        
        For AJAX requests, returns a JSON response with success data.
        For regular requests, uses the default behavior.
        
        Args:
            form: The validated form instance.
            
        Returns:
            JsonResponse for AJAX requests, HttpResponse for regular requests.
        """
        if self.is_ajax():
            response = super().form_valid(form)
            data = self.get_ajax_success_data(form)
            return JsonResponse(data, status=200)
        return super().form_valid(form)

    def form_invalid(self, form) -> JsonResponse:
        """Handle invalid form submission.
        
        For AJAX requests, returns a JSON response with error data.
        For regular requests, uses the default behavior.
        
        Args:
            form: The invalid form instance with errors.
            
        Returns:
            JsonResponse for AJAX requests, HttpResponse for regular requests.
        """
        if self.is_ajax():
            data = self.get_ajax_error_data(form)
            return JsonResponse(data, status=400)
        return super().form_invalid(form)

    def get_ajax_success_data(self, form) -> dict[str, Any]:
        """Build success response data for AJAX requests.
        
        Args:
            form: The validated form instance.
            
        Returns:
            Dictionary containing success status, message, and optional redirect URL.
        """
        data = {
            "success": True,
            "message": self.ajax_success_message,
        }
        
        if hasattr(self, "get_success_url"):
            try:
                data["redirect_url"] = self.get_success_url()
            except Exception:
                pass
                
        if hasattr(self, "object") and self.object:
            data["object_id"] = self.object.pk
            
        return data

    def get_ajax_error_data(self, form) -> dict[str, Any]:
        """Build error response data for AJAX requests.
        
        Args:
            form: The invalid form instance with errors.
            
        Returns:
            Dictionary containing success status, message, and form errors.
        """
        return {
            "success": False,
            "message": self.ajax_error_message,
            "errors": form.errors,
            "non_field_errors": form.non_field_errors(),
        }
