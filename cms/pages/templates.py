"""Template utilities for dynamic page templates.

This module provides utilities for working with dynamic templates and fields.
"""

from typing import Any

from django import template
from django.template import Context, Template
from django.utils.safestring import mark_safe

register = template.Library()


class TemplateRenderer:
    """Utility for rendering dynamic page templates.
    
    Handles rendering of pages with dynamic fields and custom templates.
    
    Example:
        renderer = TemplateRenderer()
        html = renderer.render_page(page, context_data)
    """
    
    @staticmethod
    def render_page(page: Any, context: dict[str, Any] | None = None) -> str:
        """Render a page with its dynamic fields.
        
        Args:
            page: Page instance to render.
            context: Additional context data.
            
        Returns:
            Rendered HTML string.
        """
        if context is None:
            context = {}
        
        # Add page and its dynamic fields to context
        context["page"] = page
        context["dynamic_fields"] = {
            field.field_name: field.value
            for field in page.dynamic_fields.all()
        }
        
        # Render the page content as a template
        template_obj = Template(page.content)
        rendered = template_obj.render(Context(context))
        
        return mark_safe(rendered)
    
    @staticmethod
    def get_field_value(page: Any, field_name: str, default: str = "") -> str:
        """Get the value of a dynamic field.
        
        Args:
            page: Page instance.
            field_name: Name of the field.
            default: Default value if field not found.
            
        Returns:
            Field value or default.
        """
        try:
            field = page.dynamic_fields.get(field_name=field_name)
            return field.value
        except Exception:
            return default


@register.simple_tag
def render_dynamic_field(page: Any, field_name: str) -> str:
    """Template tag to render a dynamic field value.
    
    Args:
        page: Page instance.
        field_name: Name of the field to render.
        
    Returns:
        Field value as safe HTML.
        
    Example:
        {% load templates %}
        {% render_dynamic_field page "hero_image" %}
    """
    renderer = TemplateRenderer()
    value = renderer.get_field_value(page, field_name)
    return mark_safe(value)


@register.filter
def has_dynamic_field(page: Any, field_name: str) -> bool:
    """Check if a page has a specific dynamic field.
    
    Args:
        page: Page instance.
        field_name: Name of the field.
        
    Returns:
        True if field exists, False otherwise.
        
    Example:
        {% if page|has_dynamic_field:"hero_image" %}
            <!-- Show hero image -->
        {% endif %}
    """
    return page.dynamic_fields.filter(field_name=field_name).exists()
