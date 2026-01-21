"""HTMX Components Module.

This module provides HTMX-powered components for Django applications.
Components leverage HTMX attributes for dynamic content loading and updates
without full page reloads.

Components:
    - Modals: Dynamic modal dialogs
    - Tables: Sortable, filterable data tables
    - Forms: HTMX-enabled forms with inline validation
"""

from components.htmx.modals import Modal, ConfirmModal, FormModal
from components.htmx.tables import Table, DataTable, SortableTable
from components.htmx.forms import HTMXForm, InlineForm, SearchForm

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
]
