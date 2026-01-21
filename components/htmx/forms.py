"""HTMX Form Components.

This module provides form components that use HTMX for inline validation,
dynamic field updates, and submission without page reload.

Classes:
    HTMXForm: Base HTMX-enabled form
    InlineForm: Form with inline field validation
    SearchForm: Search form with live results
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar

from django.forms import Form
from django.template.loader import render_to_string
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe


@dataclass
class HTMXForm:
    """Base HTMX form component.
    
    Wraps a Django form with HTMX attributes for dynamic behavior.
    Supports inline validation, dynamic field updates, and AJAX submission.
    
    Attributes:
        form: Django form instance
        form_id: Unique identifier for form
        action: URL to submit form to
        method: HTTP method (GET, POST, PUT, etc.)
        hx_target: HTMX target selector for response
        hx_swap: HTMX swap strategy
        hx_trigger: HTMX trigger event
        css_classes: Additional CSS classes
        show_labels: Whether to show field labels
        submit_text: Text for submit button
        show_submit: Whether to show submit button
        template_name: Template for rendering
        
    Example:
        >>> from django import forms
        >>> class ContactForm(forms.Form):
        ...     email = forms.EmailField()
        ...     message = forms.CharField(widget=forms.Textarea)
        >>> form = ContactForm()
        >>> htmx_form = HTMXForm(
        ...     form=form,
        ...     action="/api/contact/",
        ...     method="POST"
        ... )
        >>> html = htmx_form.render()
    """
    
    form: Any
    form_id: str = "htmx-form"
    action: str = ""
    method: str = "POST"
    hx_target: str = "this"
    hx_swap: str = "outerHTML"
    hx_trigger: str = "submit"
    css_classes: str = ""
    show_labels: bool = True
    submit_text: str = "Submit"
    show_submit: bool = True
    template_name: str = "components/forms.html"
    enctype: str = ""
    
    TEMPLATE_NAME: ClassVar[str] = "components/forms.html"
    
    def get_hx_attrs(self) -> dict[str, str]:
        """Get HTMX attributes for form.
        
        Returns:
            Dictionary of HTMX attribute names and values
        """
        method_attr = "hx-post" if self.method == "POST" else f"hx-{self.method.lower()}"
        
        attrs = {
            method_attr: self.action,
            "hx-target": self.hx_target,
            "hx-swap": self.hx_swap,
        }
        
        if self.hx_trigger != "submit":
            attrs["hx-trigger"] = self.hx_trigger
        
        return attrs
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for form rendering.
        
        Returns:
            Dictionary containing form properties
        """
        return {
            "htmx_form": self,
            "form": self.form,
            "form_id": self.form_id,
            "action": self.action,
            "method": self.method,
            "hx_attrs": self.get_hx_attrs(),
            "css_classes": self.css_classes,
            "show_labels": self.show_labels,
            "submit_text": self.submit_text,
            "show_submit": self.show_submit,
            "enctype": self.enctype,
        }
    
    def render(self, request: Any = None) -> SafeString:
        """Render the form component to HTML.
        
        Args:
            request: Optional Django request object
            
        Returns:
            Rendered HTML as SafeString
        """
        context = self.get_context()
        if request:
            context["request"] = request
        return mark_safe(
            render_to_string(self.template_name, context, request=request)
        )
    
    def __str__(self) -> str:
        """String representation of form.
        
        Returns:
            Form ID
        """
        return self.form_id


@dataclass
class InlineForm(HTMXForm):
    """Form with inline field validation.
    
    Form that validates fields individually as user types or changes values.
    Provides immediate feedback without full form submission.
    
    Attributes:
        validate_url: URL for field validation
        validate_trigger: Event that triggers validation
        validate_delay: Delay before validation (milliseconds)
        
    Example:
        >>> form = UserForm()
        >>> inline_form = InlineForm(
        ...     form=form,
        ...     action="/api/users/",
        ...     validate_url="/api/validate-field/",
        ...     validate_trigger="keyup changed delay:500ms"
        ... )
    """
    
    validate_url: str = ""
    validate_trigger: str = "keyup changed delay:500ms"
    validate_delay: int = 500
    show_field_errors: bool = True
    
    def get_field_hx_attrs(self, field_name: str) -> dict[str, str]:
        """Get HTMX attributes for individual field.
        
        Args:
            field_name: Name of form field
            
        Returns:
            Dictionary of HTMX attributes
        """
        if not self.validate_url:
            return {}
        
        return {
            "hx-post": self.validate_url,
            "hx-trigger": self.validate_trigger,
            "hx-target": f"#error-{field_name}",
            "hx-swap": "innerHTML",
            "hx-include": f"[name='{field_name}']",
        }
    
    def get_context(self) -> dict[str, Any]:
        """Build template context including validation.
        
        Returns:
            Dictionary with form and validation properties
        """
        context = super().get_context()
        context.update({
            "is_inline_form": True,
            "validate_url": self.validate_url,
            "validate_trigger": self.validate_trigger,
            "validate_delay": self.validate_delay,
            "show_field_errors": self.show_field_errors,
        })
        return context


@dataclass
class SearchForm(HTMXForm):
    """Search form with live results.
    
    Form that displays search results dynamically as user types.
    Uses HTMX to fetch and display results without page reload.
    
    Attributes:
        search_url: URL to fetch search results
        results_target: Target selector for results
        min_length: Minimum search query length
        debounce_delay: Delay before search (milliseconds)
        placeholder: Placeholder text for input
        
    Example:
        >>> search = SearchForm(
        ...     search_url="/api/search/",
        ...     results_target="#search-results",
        ...     min_length=3,
        ...     placeholder="Search articles..."
        ... )
    """
    
    search_url: str = ""
    results_target: str = "#search-results"
    min_length: int = 2
    debounce_delay: int = 300
    placeholder: str = "Search..."
    show_submit: bool = False
    clear_button: bool = True
    
    def __post_init__(self) -> None:
        """Initialize search form with default values."""
        self.method = "GET"
        self.hx_trigger = f"keyup changed delay:{self.debounce_delay}ms"
        self.hx_target = self.results_target
        self.hx_swap = "innerHTML"
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for search form.
        
        Returns:
            Dictionary with search form properties
        """
        context = super().get_context()
        context.update({
            "is_search_form": True,
            "search_url": self.search_url,
            "results_target": self.results_target,
            "min_length": self.min_length,
            "debounce_delay": self.debounce_delay,
            "placeholder": self.placeholder,
            "clear_button": self.clear_button,
        })
        return context
