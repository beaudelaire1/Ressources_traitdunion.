"""Alpine.js Components.

This module provides client-side interactive components using Alpine.js.
Components handle UI state and interactions without server round-trips.

Classes:
    AlpineComponent: Base Alpine.js component
    Dropdown: Dropdown menu
    Tabs: Tab navigation
    Accordion: Collapsible sections
    Toast: Notification toasts
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar

from django.template.loader import render_to_string
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe


@dataclass
class AlpineComponent:
    """Base Alpine.js component.
    
    Base class for Alpine.js-powered components. Provides common
    functionality for generating Alpine.js data and directives.
    
    Attributes:
        component_id: Unique identifier
        x_data: Alpine.js data object as dict
        css_classes: Additional CSS classes
        template_name: Template for rendering
        
    Example:
        >>> component = AlpineComponent(
        ...     component_id="my-component",
        ...     x_data={"open": False, "count": 0}
        ... )
    """
    
    component_id: str
    x_data: dict[str, Any] = field(default_factory=dict)
    css_classes: str = ""
    template_name: str = "components/alpine_base.html"
    
    def get_x_data_string(self) -> str:
        """Convert x-data dict to JavaScript object string.
        
        Returns:
            JavaScript object literal string
        """
        if not self.x_data:
            return "{}"
        
        items = []
        for key, value in self.x_data.items():
            if isinstance(value, bool):
                js_value = "true" if value else "false"
            elif isinstance(value, str):
                js_value = f"'{value}'"
            elif isinstance(value, (int, float)):
                js_value = str(value)
            elif value is None:
                js_value = "null"
            else:
                js_value = str(value)
            
            items.append(f"{key}: {js_value}")
        
        return "{" + ", ".join(items) + "}"
    
    def get_context(self) -> dict[str, Any]:
        """Build template context.
        
        Returns:
            Dictionary containing component properties
        """
        return {
            "component": self,
            "component_id": self.component_id,
            "x_data": self.get_x_data_string(),
            "css_classes": self.css_classes,
        }
    
    def render(self, request: Any = None) -> SafeString:
        """Render component to HTML.
        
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


@dataclass
class Dropdown(AlpineComponent):
    """Alpine.js dropdown menu component.
    
    A dropdown menu that opens/closes on click. Supports keyboard
    navigation and click-outside-to-close behavior.
    
    Attributes:
        button_text: Text for trigger button
        items: List of menu items (dicts with 'label', 'url', 'icon')
        position: Menu position ('left', 'right', 'center')
        button_css: CSS classes for button
        menu_css: CSS classes for menu
        
    Example:
        >>> dropdown = Dropdown(
        ...     component_id="user-menu",
        ...     button_text="User Menu",
        ...     items=[
        ...         {"label": "Profile", "url": "/profile/"},
        ...         {"label": "Settings", "url": "/settings/"},
        ...         {"label": "Logout", "url": "/logout/"},
        ...     ]
        ... )
    """
    
    button_text: str = "Menu"
    items: list[dict[str, str]] = field(default_factory=list)
    position: str = "left"
    button_css: str = ""
    menu_css: str = ""
    show_arrow: bool = True
    template_name: str = "components/dropdown.html"
    
    def __post_init__(self) -> None:
        """Initialize dropdown with default Alpine.js data."""
        self.x_data = {
            "open": False,
            "toggle": "function() { this.open = !this.open }",
            "close": "function() { this.open = false }",
        }
    
    def get_position_classes(self) -> str:
        """Get CSS classes for menu positioning.
        
        Returns:
            CSS classes for menu position
        """
        positions = {
            "left": "left-0",
            "right": "right-0",
            "center": "left-1/2 -translate-x-1/2",
        }
        return positions.get(self.position, positions["left"])
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for dropdown.
        
        Returns:
            Dictionary with dropdown properties
        """
        context = super().get_context()
        context.update({
            "button_text": self.button_text,
            "items": self.items,
            "position": self.position,
            "position_classes": self.get_position_classes(),
            "button_css": self.button_css,
            "menu_css": self.menu_css,
            "show_arrow": self.show_arrow,
        })
        return context


@dataclass
class Tabs(AlpineComponent):
    """Alpine.js tabs component.
    
    Tabbed interface for organizing content into separate panels.
    Only one panel is visible at a time.
    
    Attributes:
        tabs: List of tab dicts with 'id', 'label', 'content'
        active_tab: ID of initially active tab
        orientation: Tab orientation ('horizontal', 'vertical')
        
    Example:
        >>> tabs = Tabs(
        ...     component_id="content-tabs",
        ...     tabs=[
        ...         {"id": "tab1", "label": "Overview", "content": "<p>...</p>"},
        ...         {"id": "tab2", "label": "Details", "content": "<p>...</p>"},
        ...     ],
        ...     active_tab="tab1"
        ... )
    """
    
    tabs: list[dict[str, str]] = field(default_factory=list)
    active_tab: str = ""
    orientation: str = "horizontal"
    tab_css: str = ""
    panel_css: str = ""
    template_name: str = "components/tabs.html"
    
    def __post_init__(self) -> None:
        """Initialize tabs with default Alpine.js data."""
        if not self.active_tab and self.tabs:
            self.active_tab = self.tabs[0]["id"]
        
        self.x_data = {
            "activeTab": f"'{self.active_tab}'",
            "switchTab": "function(tab) { this.activeTab = tab }",
        }
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for tabs.
        
        Returns:
            Dictionary with tabs properties
        """
        context = super().get_context()
        context.update({
            "tabs": self.tabs,
            "active_tab": self.active_tab,
            "orientation": self.orientation,
            "tab_css": self.tab_css,
            "panel_css": self.panel_css,
        })
        return context


@dataclass
class Accordion(AlpineComponent):
    """Alpine.js accordion component.
    
    Collapsible sections where clicking a header toggles content visibility.
    Supports single or multiple open sections.
    
    Attributes:
        sections: List of section dicts with 'id', 'title', 'content'
        allow_multiple: Whether multiple sections can be open
        open_sections: List of initially open section IDs
        
    Example:
        >>> accordion = Accordion(
        ...     component_id="faq",
        ...     sections=[
        ...         {"id": "q1", "title": "Question 1?", "content": "Answer..."},
        ...         {"id": "q2", "title": "Question 2?", "content": "Answer..."},
        ...     ],
        ...     allow_multiple=False
        ... )
    """
    
    sections: list[dict[str, str]] = field(default_factory=list)
    allow_multiple: bool = False
    open_sections: list[str] = field(default_factory=list)
    header_css: str = ""
    content_css: str = ""
    template_name: str = "components/accordion.html"
    
    def __post_init__(self) -> None:
        """Initialize accordion with default Alpine.js data."""
        open_sections_str = "[" + ", ".join(f"'{s}'" for s in self.open_sections) + "]"
        
        if self.allow_multiple:
            toggle_fn = """function(id) {
                if (this.openSections.includes(id)) {
                    this.openSections = this.openSections.filter(s => s !== id);
                } else {
                    this.openSections.push(id);
                }
            }"""
        else:
            toggle_fn = """function(id) {
                this.openSections = this.openSections.includes(id) ? [] : [id];
            }"""
        
        self.x_data = {
            "openSections": open_sections_str,
            "toggle": toggle_fn,
            "isOpen": "function(id) { return this.openSections.includes(id) }",
        }
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for accordion.
        
        Returns:
            Dictionary with accordion properties
        """
        context = super().get_context()
        context.update({
            "sections": self.sections,
            "allow_multiple": self.allow_multiple,
            "open_sections": self.open_sections,
            "header_css": self.header_css,
            "content_css": self.content_css,
        })
        return context


@dataclass
class Toast(AlpineComponent):
    """Alpine.js toast notification component.
    
    Displays temporary notification messages that auto-dismiss.
    
    Attributes:
        message: Notification message
        type: Toast type ('success', 'error', 'warning', 'info')
        duration: Auto-dismiss duration in milliseconds
        position: Screen position ('top-right', 'top-left', etc.)
        
    Example:
        >>> toast = Toast(
        ...     component_id="notification",
        ...     message="Item saved successfully!",
        ...     type="success",
        ...     duration=3000
        ... )
    """
    
    message: str = ""
    toast_type: str = "info"
    duration: int = 3000
    position: str = "top-right"
    show_close: bool = True
    template_name: str = "components/notifications.html"
    
    POSITION_CLASSES: ClassVar[dict[str, str]] = {
        "top-right": "top-4 right-4",
        "top-left": "top-4 left-4",
        "top-center": "top-4 left-1/2 -translate-x-1/2",
        "bottom-right": "bottom-4 right-4",
        "bottom-left": "bottom-4 left-4",
        "bottom-center": "bottom-4 left-1/2 -translate-x-1/2",
    }
    
    TYPE_CLASSES: ClassVar[dict[str, str]] = {
        "success": "bg-green-500 text-white",
        "error": "bg-red-500 text-white",
        "warning": "bg-yellow-500 text-white",
        "info": "bg-blue-500 text-white",
    }
    
    def __post_init__(self) -> None:
        """Initialize toast with Alpine.js data."""
        self.x_data = {
            "show": True,
            "message": f"'{self.message}'",
            "close": "function() { this.show = false }",
        }
    
    def get_position_class(self) -> str:
        """Get CSS class for toast position.
        
        Returns:
            Position CSS classes
        """
        return self.POSITION_CLASSES.get(self.position, self.POSITION_CLASSES["top-right"])
    
    def get_type_class(self) -> str:
        """Get CSS class for toast type.
        
        Returns:
            Type CSS classes
        """
        return self.TYPE_CLASSES.get(self.toast_type, self.TYPE_CLASSES["info"])
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for toast.
        
        Returns:
            Dictionary with toast properties
        """
        context = super().get_context()
        context.update({
            "message": self.message,
            "toast_type": self.toast_type,
            "duration": self.duration,
            "position": self.position,
            "position_class": self.get_position_class(),
            "type_class": self.get_type_class(),
            "show_close": self.show_close,
        })
        return context
