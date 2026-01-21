"""HTMX Modal Components.

This module provides modal dialog components that use HTMX for dynamic
content loading and server-side rendering.

Classes:
    Modal: Base modal component
    ConfirmModal: Confirmation dialog modal
    FormModal: Modal containing a form
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar

from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe


@dataclass
class Modal:
    """Base HTMX modal component.
    
    A flexible modal dialog that uses HTMX to load content dynamically
    from the server. Supports various sizes, animations, and customization.
    
    Attributes:
        title: Modal title text
        content: Modal body content (HTML string)
        modal_id: Unique identifier for the modal
        size: Modal size ('sm', 'md', 'lg', 'xl', 'full')
        closeable: Whether modal can be closed by user
        backdrop: Whether to show backdrop
        show_footer: Whether to show footer section
        footer_content: Custom footer content
        css_classes: Additional CSS classes
        hx_target: HTMX target selector for responses
        hx_swap: HTMX swap strategy
        template_name: Template to use for rendering
        
    Example:
        >>> modal = Modal(
        ...     title="User Details",
        ...     content="<p>User information here</p>",
        ...     size="lg"
        ... )
        >>> html = modal.render()
    """
    
    title: str
    content: str = ""
    modal_id: str = "modal"
    size: str = "md"
    closeable: bool = True
    backdrop: bool = True
    show_footer: bool = True
    footer_content: str = ""
    css_classes: str = ""
    hx_target: str = "this"
    hx_swap: str = "outerHTML"
    template_name: str = "components/modals.html"
    
    TEMPLATE_NAME: ClassVar[str] = "components/modals.html"
    SIZE_CLASSES: ClassVar[dict[str, str]] = {
        "sm": "max-w-sm",
        "md": "max-w-md",
        "lg": "max-w-lg",
        "xl": "max-w-xl",
        "2xl": "max-w-2xl",
        "full": "max-w-full",
    }
    
    def get_size_class(self) -> str:
        """Get Tailwind CSS class for modal size.
        
        Returns:
            CSS class string for the specified size
        """
        return self.SIZE_CLASSES.get(self.size, self.SIZE_CLASSES["md"])
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for modal rendering.
        
        Returns:
            Dictionary containing all modal properties for template
        """
        return {
            "modal": self,
            "title": self.title,
            "content": mark_safe(self.content),
            "modal_id": self.modal_id,
            "size_class": self.get_size_class(),
            "closeable": self.closeable,
            "backdrop": self.backdrop,
            "show_footer": self.show_footer,
            "footer_content": mark_safe(self.footer_content),
            "css_classes": self.css_classes,
            "hx_target": self.hx_target,
            "hx_swap": self.hx_swap,
        }
    
    def render(self, request: Any = None) -> SafeString:
        """Render the modal component to HTML.
        
        Args:
            request: Optional Django request object for context processors
            
        Returns:
            Rendered HTML as a SafeString
        """
        context = self.get_context()
        if request:
            context["request"] = request
        return mark_safe(
            render_to_string(self.template_name, context, request=request)
        )
    
    def __str__(self) -> str:
        """String representation of modal.
        
        Returns:
            Modal title
        """
        return self.title


@dataclass
class ConfirmModal(Modal):
    """Confirmation modal for user actions.
    
    A specialized modal for confirming dangerous or important actions.
    Includes customizable buttons for confirm/cancel actions.
    
    Attributes:
        confirm_text: Text for confirm button
        cancel_text: Text for cancel button
        confirm_url: URL to POST on confirmation
        confirm_method: HTTP method for confirmation (POST, DELETE, etc.)
        danger: Whether this is a dangerous action (red button)
        
    Example:
        >>> modal = ConfirmModal(
        ...     title="Delete Item",
        ...     content="Are you sure you want to delete this item?",
        ...     confirm_url="/api/items/123/delete/",
        ...     danger=True
        ... )
    """
    
    confirm_text: str = "Confirm"
    cancel_text: str = "Cancel"
    confirm_url: str = ""
    confirm_method: str = "POST"
    danger: bool = False
    
    def get_context(self) -> dict[str, Any]:
        """Build template context including confirmation options.
        
        Returns:
            Dictionary with modal and confirmation properties
        """
        context = super().get_context()
        context.update({
            "is_confirm_modal": True,
            "confirm_text": self.confirm_text,
            "cancel_text": self.cancel_text,
            "confirm_url": self.confirm_url,
            "confirm_method": self.confirm_method,
            "danger": self.danger,
        })
        return context


@dataclass
class FormModal(Modal):
    """Modal containing a Django form.
    
    Displays a Django form inside a modal with HTMX for inline validation
    and submission without page reload.
    
    Attributes:
        form: Django form instance
        form_action: URL to submit form to
        form_method: HTTP method for form submission
        submit_text: Text for submit button
        
    Example:
        >>> from django import forms
        >>> class UserForm(forms.Form):
        ...     name = forms.CharField()
        >>> form = UserForm()
        >>> modal = FormModal(
        ...     title="Edit User",
        ...     form=form,
        ...     form_action="/api/users/123/",
        ...     form_method="PUT"
        ... )
    """
    
    form: Any = None
    form_action: str = ""
    form_method: str = "POST"
    submit_text: str = "Submit"
    form_css_classes: str = ""
    
    def get_context(self) -> dict[str, Any]:
        """Build template context including form.
        
        Returns:
            Dictionary with modal and form properties
        """
        context = super().get_context()
        context.update({
            "is_form_modal": True,
            "form": self.form,
            "form_action": self.form_action,
            "form_method": self.form_method,
            "submit_text": self.submit_text,
            "form_css_classes": self.form_css_classes,
        })
        return context
