"""Django UI Components Package.

This package provides reusable UI components for Django applications
using HTMX and Alpine.js for modern, reactive user interfaces.

The package includes:
    - HTMX components for dynamic server-side rendering
    - Alpine.js components for client-side interactivity
    - Template components for common UI patterns
    - Utility functions for component rendering

Example:
    >>> from components.htmx import Modal
    >>> modal = Modal(title="Confirm Action", content="Are you sure?")
    >>> html = modal.render()
"""

__version__ = "1.0.0"
__author__ = "Trait d'Union"

from components.htmx.modals import Modal, ConfirmModal, FormModal
from components.htmx.tables import Table, DataTable, SortableTable
from components.htmx.forms import HTMXForm, InlineForm, SearchForm
from components.alpine.components import (
    AlpineComponent,
    Dropdown,
    Tabs,
    Accordion,
)

__all__ = [
    "Modal",
    "ConfirmModal",
    "FormModal",
    "Table",
    "DataTable",
    "SortableTable",
    "HTMXForm",
    "InlineForm",
    "SearchForm",
    "AlpineComponent",
    "Dropdown",
    "Tabs",
    "Accordion",
]
