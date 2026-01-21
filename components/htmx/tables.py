"""HTMX Table Components.

This module provides table components with HTMX for dynamic sorting,
filtering, and pagination without full page reloads.

Classes:
    Table: Base table component
    DataTable: Table with pagination and filtering
    SortableTable: Table with sortable columns
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar, Sequence

from django.core.paginator import Paginator
from django.db.models import QuerySet
from django.template.loader import render_to_string
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe


@dataclass
class Column:
    """Table column definition.
    
    Attributes:
        name: Column identifier (field name)
        label: Display label for column header
        sortable: Whether column can be sorted
        searchable: Whether column can be searched
        css_classes: Additional CSS classes for column
        width: Column width (CSS value)
        accessor: Function to get cell value from row
    """
    
    name: str
    label: str
    sortable: bool = True
    searchable: bool = True
    css_classes: str = ""
    width: str = ""
    accessor: Any = None
    
    def get_value(self, obj: Any) -> Any:
        """Get column value from object.
        
        Args:
            obj: Object to extract value from
            
        Returns:
            Column value for the object
        """
        if self.accessor:
            return self.accessor(obj)
        return getattr(obj, self.name, "")


@dataclass
class Table:
    """Base HTMX table component.
    
    A flexible table component that uses HTMX for dynamic updates.
    Supports custom columns, styling, and row templates.
    
    Attributes:
        columns: List of Column objects defining table structure
        data: Sequence of objects to display
        table_id: Unique identifier for table
        css_classes: Additional CSS classes
        show_header: Whether to show table header
        empty_message: Message when no data
        row_css_classes: CSS classes for table rows
        template_name: Template for rendering
        
    Example:
        >>> columns = [
        ...     Column("name", "Name"),
        ...     Column("email", "Email", sortable=False),
        ... ]
        >>> table = Table(
        ...     columns=columns,
        ...     data=User.objects.all()
        ... )
        >>> html = table.render()
    """
    
    columns: list[Column] = field(default_factory=list)
    data: Sequence[Any] = field(default_factory=list)
    table_id: str = "table"
    css_classes: str = ""
    show_header: bool = True
    empty_message: str = "No data available"
    row_css_classes: str = ""
    template_name: str = "components/tables.html"
    
    TEMPLATE_NAME: ClassVar[str] = "components/tables.html"
    
    def get_rows(self) -> list[dict[str, Any]]:
        """Build row data from objects.
        
        Returns:
            List of dictionaries with row data
        """
        rows = []
        for obj in self.data:
            row = {
                "object": obj,
                "cells": [
                    {
                        "column": col,
                        "value": col.get_value(obj),
                    }
                    for col in self.columns
                ],
            }
            rows.append(row)
        return rows
    
    def get_context(self) -> dict[str, Any]:
        """Build template context for table rendering.
        
        Returns:
            Dictionary containing table properties
        """
        return {
            "table": self,
            "columns": self.columns,
            "rows": self.get_rows(),
            "table_id": self.table_id,
            "css_classes": self.css_classes,
            "show_header": self.show_header,
            "empty_message": self.empty_message,
            "row_css_classes": self.row_css_classes,
        }
    
    def render(self, request: Any = None) -> SafeString:
        """Render the table component to HTML.
        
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
class DataTable(Table):
    """Table with pagination and filtering.
    
    Enhanced table component with server-side pagination and filtering
    capabilities using HTMX for seamless updates.
    
    Attributes:
        page: Current page number
        per_page: Items per page
        total_count: Total number of items
        search_query: Current search query
        filter_url: URL for filtering/pagination
        show_pagination: Whether to show pagination controls
        
    Example:
        >>> queryset = Article.objects.all()
        >>> table = DataTable(
        ...     columns=[Column("title", "Title"), Column("author", "Author")],
        ...     data=queryset,
        ...     page=1,
        ...     per_page=20,
        ...     filter_url="/api/articles/"
        ... )
    """
    
    page: int = 1
    per_page: int = 25
    total_count: int = 0
    search_query: str = ""
    filter_url: str = ""
    show_pagination: bool = True
    show_search: bool = True
    
    def __post_init__(self) -> None:
        """Initialize pagination after dataclass creation."""
        if isinstance(self.data, QuerySet):
            self.total_count = self.data.count()
            paginator = Paginator(self.data, self.per_page)
            self.data = paginator.get_page(self.page).object_list
    
    def get_context(self) -> dict[str, Any]:
        """Build template context including pagination.
        
        Returns:
            Dictionary with table and pagination properties
        """
        context = super().get_context()
        
        total_pages = (self.total_count + self.per_page - 1) // self.per_page
        
        context.update({
            "is_data_table": True,
            "page": self.page,
            "per_page": self.per_page,
            "total_count": self.total_count,
            "total_pages": total_pages,
            "search_query": self.search_query,
            "filter_url": self.filter_url,
            "show_pagination": self.show_pagination,
            "show_search": self.show_search,
            "has_previous": self.page > 1,
            "has_next": self.page < total_pages,
            "previous_page": self.page - 1,
            "next_page": self.page + 1,
        })
        return context


@dataclass
class SortableTable(DataTable):
    """Table with sortable columns.
    
    Table that allows clicking column headers to sort data. Uses HTMX
    to fetch sorted data from server without page reload.
    
    Attributes:
        sort_by: Current sort column name
        sort_direction: Sort direction ('asc' or 'desc')
        sort_url: URL for sorting requests
        
    Example:
        >>> table = SortableTable(
        ...     columns=[
        ...         Column("name", "Name", sortable=True),
        ...         Column("created", "Created", sortable=True),
        ...     ],
        ...     data=queryset,
        ...     sort_by="name",
        ...     sort_direction="asc",
        ...     sort_url="/api/items/"
        ... )
    """
    
    sort_by: str = ""
    sort_direction: str = "asc"
    sort_url: str = ""
    
    def get_sort_icon(self, column: Column) -> str:
        """Get sort icon for column header.
        
        Args:
            column: Column to get icon for
            
        Returns:
            Icon HTML string
        """
        if not column.sortable:
            return ""
        
        if self.sort_by == column.name:
            icon = "↑" if self.sort_direction == "asc" else "↓"
            return f'<span class="ml-1">{icon}</span>'
        
        return '<span class="ml-1 text-gray-400">↕</span>'
    
    def get_sort_params(self, column: Column) -> dict[str, str]:
        """Get URL parameters for sorting by column.
        
        Args:
            column: Column to sort by
            
        Returns:
            Dictionary of URL parameters
        """
        if self.sort_by == column.name:
            new_direction = "desc" if self.sort_direction == "asc" else "asc"
        else:
            new_direction = "asc"
        
        return {
            "sort_by": column.name,
            "sort_direction": new_direction,
        }
    
    def get_context(self) -> dict[str, Any]:
        """Build template context including sort info.
        
        Returns:
            Dictionary with table and sort properties
        """
        context = super().get_context()
        context.update({
            "is_sortable_table": True,
            "sort_by": self.sort_by,
            "sort_direction": self.sort_direction,
            "sort_url": self.sort_url,
        })
        return context
