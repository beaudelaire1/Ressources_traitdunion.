"""
Django UI Components - Usage Examples

This file demonstrates how to use the components package in various scenarios.
Run this in a Django shell or use as reference for your views.
"""

from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import render
from django.views.generic import ListView, CreateView, UpdateView

# Import components
from components.htmx import (
    Modal,
    ConfirmModal,
    FormModal,
    Table,
    DataTable,
    SortableTable,
    HTMXForm,
    InlineForm,
    SearchForm,
)
from components.htmx.tables import Column
from components.alpine import Dropdown, Tabs, Accordion, Toast


# ============================================================================
# Example 1: Basic Modal
# ============================================================================

def example_modal_view(request):
    """Display a simple modal dialog."""
    modal = Modal(
        title="Welcome!",
        content="<p>Thank you for visiting our site.</p>",
        size="md",
        closeable=True
    )
    
    return render(request, 'examples/modal.html', {
        'modal': modal.render(request),
    })


# ============================================================================
# Example 2: Confirmation Modal for Delete Action
# ============================================================================

def example_delete_confirmation(request, item_id):
    """Show confirmation dialog before deleting an item."""
    modal = ConfirmModal(
        title="Delete Item",
        content="<p>Are you sure you want to delete this item? This action cannot be undone.</p>",
        confirm_url=f"/api/items/{item_id}/delete/",
        confirm_method="DELETE",
        confirm_text="Yes, Delete",
        cancel_text="Cancel",
        danger=True
    )
    
    return render(request, 'examples/confirm.html', {
        'modal': modal.render(request),
    })


# ============================================================================
# Example 3: Form Modal
# ============================================================================

from django import forms


class UserForm(forms.Form):
    """Example form."""
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=150)


def example_form_modal(request):
    """Display a form inside a modal."""
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            # Process form...
            if request.htmx:
                return HttpResponse(status=204)  # Success for HTMX
    else:
        form = UserForm()
    
    modal = FormModal(
        title="Create User",
        form=form,
        form_action="/users/create/",
        submit_text="Create User"
    )
    
    return render(request, 'examples/form_modal.html', {
        'modal': modal.render(request),
    })


# ============================================================================
# Example 4: Basic Table
# ============================================================================

def example_table(request):
    """Display a simple data table."""
    columns = [
        Column("username", "Username", sortable=True),
        Column("email", "Email", sortable=True),
        Column("first_name", "First Name"),
        Column("last_name", "Last Name"),
        Column("is_active", "Active", css_classes="text-center"),
    ]
    
    table = Table(
        columns=columns,
        data=User.objects.all()[:50],
        table_id="users-table",
        show_header=True,
        empty_message="No users found"
    )
    
    return render(request, 'examples/table.html', {
        'table': table.render(request),
    })


# ============================================================================
# Example 5: Data Table with Pagination and Search
# ============================================================================

def example_data_table(request):
    """Display a data table with pagination and search."""
    page = int(request.GET.get('page', 1))
    search = request.GET.get('search', '')
    
    # Build queryset
    queryset = User.objects.all()
    if search:
        queryset = queryset.filter(
            username__icontains=search
        ) | queryset.filter(
            email__icontains=search
        )
    
    columns = [
        Column("id", "ID", sortable=False, width="80px"),
        Column("username", "Username", sortable=True),
        Column("email", "Email", sortable=True),
        Column("date_joined", "Joined", sortable=True),
    ]
    
    table = DataTable(
        columns=columns,
        data=queryset,
        page=page,
        per_page=25,
        search_query=search,
        filter_url="/users/",
        show_pagination=True,
        show_search=True
    )
    
    if request.htmx:
        # Return only table for HTMX requests
        return HttpResponse(table.render(request))
    
    return render(request, 'examples/data_table.html', {
        'table': table.render(request),
    })


# ============================================================================
# Example 6: Sortable Table
# ============================================================================

def example_sortable_table(request):
    """Display a sortable data table."""
    sort_by = request.GET.get('sort_by', 'username')
    sort_direction = request.GET.get('sort_direction', 'asc')
    
    # Build queryset with sorting
    order_prefix = '' if sort_direction == 'asc' else '-'
    queryset = User.objects.order_by(f'{order_prefix}{sort_by}')
    
    columns = [
        Column("username", "Username", sortable=True),
        Column("email", "Email", sortable=True),
        Column("first_name", "First Name", sortable=True),
        Column("date_joined", "Joined", sortable=True),
    ]
    
    table = SortableTable(
        columns=columns,
        data=queryset,
        sort_by=sort_by,
        sort_direction=sort_direction,
        sort_url="/users/sortable/",
        page=1,
        per_page=50
    )
    
    if request.htmx:
        return HttpResponse(table.render(request))
    
    return render(request, 'examples/sortable_table.html', {
        'table': table.render(request),
    })


# ============================================================================
# Example 7: HTMX Form with Inline Validation
# ============================================================================

def example_inline_form(request):
    """Form with inline field validation."""
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            # Process form...
            if request.htmx:
                return HttpResponse('<div class="text-green-600">Success!</div>')
    else:
        form = UserForm()
    
    inline_form = InlineForm(
        form=form,
        action="/users/create/",
        validate_url="/users/validate-field/",
        validate_trigger="keyup changed delay:500ms",
        submit_text="Create User"
    )
    
    return render(request, 'examples/inline_form.html', {
        'inline_form': inline_form.render(request),
    })


def validate_field(request):
    """Validate individual form field."""
    field_name = request.POST.get('field_name')
    field_value = request.POST.get(field_name)
    
    # Validate field...
    if not field_value:
        return HttpResponse('<span class="text-red-600">This field is required</span>')
    
    return HttpResponse('<span class="text-green-600">✓</span>')


# ============================================================================
# Example 8: Search Form with Live Results
# ============================================================================

def example_search(request):
    """Search form with live results."""
    search_form = SearchForm(
        search_url="/search/api/",
        results_target="#search-results",
        placeholder="Search users...",
        min_length=2,
        debounce_delay=300
    )
    
    return render(request, 'examples/search.html', {
        'search_form': search_form.render(request),
    })


def search_api(request):
    """API endpoint for search results."""
    query = request.GET.get('q', '')
    
    if len(query) < 2:
        return HttpResponse('<p class="text-gray-500">Type at least 2 characters...</p>')
    
    results = User.objects.filter(username__icontains=query)[:10]
    
    if not results:
        return HttpResponse('<p class="text-gray-500">No results found</p>')
    
    html = '<ul class="divide-y divide-gray-200">'
    for user in results:
        html += f'''
        <li class="py-3 px-4 hover:bg-gray-50">
            <div class="flex items-center">
                <div class="ml-3">
                    <p class="text-sm font-medium text-gray-900">{user.username}</p>
                    <p class="text-sm text-gray-500">{user.email}</p>
                </div>
            </div>
        </li>
        '''
    html += '</ul>'
    
    return HttpResponse(html)


# ============================================================================
# Example 9: Dropdown Menu
# ============================================================================

def example_dropdown(request):
    """Display a dropdown menu."""
    dropdown = Dropdown(
        component_id="actions-menu",
        button_text="Actions",
        items=[
            {"label": "Edit", "url": "/edit/", "icon": "✏️"},
            {"label": "Duplicate", "url": "/duplicate/", "icon": "📋"},
            {"label": "Delete", "url": "/delete/", "icon": "🗑️"},
        ],
        position="right",
        show_arrow=True
    )
    
    return render(request, 'examples/dropdown.html', {
        'dropdown': dropdown.render(request),
    })


# ============================================================================
# Example 10: Tabs Component
# ============================================================================

def example_tabs(request):
    """Display tabbed content."""
    tabs = Tabs(
        component_id="user-tabs",
        tabs=[
            {
                "id": "profile",
                "label": "Profile",
                "content": "<p>Profile information goes here...</p>"
            },
            {
                "id": "settings",
                "label": "Settings",
                "content": "<p>Settings options go here...</p>"
            },
            {
                "id": "activity",
                "label": "Activity",
                "content": "<p>Activity log goes here...</p>"
            },
        ],
        active_tab="profile",
        orientation="horizontal"
    )
    
    return render(request, 'examples/tabs.html', {
        'tabs': tabs.render(request),
    })


# ============================================================================
# Example 11: Accordion Component
# ============================================================================

def example_accordion(request):
    """Display an accordion FAQ."""
    accordion = Accordion(
        component_id="faq",
        sections=[
            {
                "id": "q1",
                "title": "What is HTMX?",
                "content": "<p>HTMX is a library that allows you to access modern browser features directly from HTML...</p>"
            },
            {
                "id": "q2",
                "title": "What is Alpine.js?",
                "content": "<p>Alpine.js is a rugged, minimal framework for composing behavior directly in your markup...</p>"
            },
            {
                "id": "q3",
                "title": "How do I get started?",
                "content": "<p>Just include the CDN scripts in your base template and start using components!</p>"
            },
        ],
        allow_multiple=False,
        open_sections=["q1"]
    )
    
    return render(request, 'examples/accordion.html', {
        'accordion': accordion.render(request),
    })


# ============================================================================
# Example 12: Toast Notifications
# ============================================================================

def example_notifications(request):
    """Display toast notifications."""
    toasts = [
        Toast(
            component_id="success-toast",
            message="Operation completed successfully!",
            toast_type="success",
            duration=3000,
            position="top-right"
        ),
        Toast(
            component_id="error-toast",
            message="An error occurred. Please try again.",
            toast_type="error",
            duration=5000,
            position="top-right"
        ),
    ]
    
    return render(request, 'examples/notifications.html', {
        'toasts': toasts,
    })


# ============================================================================
# Example 13: Complete ListView with Components
# ============================================================================

class UserListView(ListView):
    """Complete example of ListView with components."""
    model = User
    template_name = 'users/list.html'
    paginate_by = 25
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Handle search
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(username__icontains=search)
        
        # Handle sorting
        sort_by = self.request.GET.get('sort_by', 'username')
        sort_direction = self.request.GET.get('sort_direction', 'asc')
        order_prefix = '' if sort_direction == 'asc' else '-'
        queryset = queryset.order_by(f'{order_prefix}{sort_by}')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Create table component
        columns = [
            Column("username", "Username", sortable=True),
            Column("email", "Email", sortable=True),
            Column("first_name", "First Name", sortable=True),
            Column("last_name", "Last Name", sortable=True),
            Column("is_active", "Active", sortable=True),
        ]
        
        table = SortableTable(
            columns=columns,
            data=self.get_queryset(),
            page=context['page_obj'].number,
            per_page=self.paginate_by,
            search_query=self.request.GET.get('search', ''),
            sort_by=self.request.GET.get('sort_by', 'username'),
            sort_direction=self.request.GET.get('sort_direction', 'asc'),
            filter_url=self.request.path,
            show_search=True,
            show_pagination=True
        )
        
        context['table'] = table
        
        # Add action dropdown
        context['actions_dropdown'] = Dropdown(
            component_id="bulk-actions",
            button_text="Bulk Actions",
            items=[
                {"label": "Export Selected", "url": "#"},
                {"label": "Delete Selected", "url": "#"},
            ]
        )
        
        return context


# ============================================================================
# Example 14: Custom Column Renderer
# ============================================================================

def status_badge(obj):
    """Custom renderer for status column."""
    if obj.is_active:
        return '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-green-100 text-green-800">Active</span>'
    return '<span class="px-2 py-1 text-xs font-semibold rounded-full bg-red-100 text-red-800">Inactive</span>'


def example_custom_column(request):
    """Table with custom column renderer."""
    columns = [
        Column("username", "Username"),
        Column("email", "Email"),
        Column("is_active", "Status", accessor=status_badge, sortable=False),
    ]
    
    table = Table(
        columns=columns,
        data=User.objects.all()[:20]
    )
    
    return render(request, 'examples/custom_column.html', {
        'table': table.render(request),
    })


# ============================================================================
# URL Configuration Example
# ============================================================================

"""
from django.urls import path
from . import examples

urlpatterns = [
    path('examples/modal/', examples.example_modal_view),
    path('examples/delete/<int:item_id>/', examples.example_delete_confirmation),
    path('examples/form-modal/', examples.example_form_modal),
    path('examples/table/', examples.example_table),
    path('examples/data-table/', examples.example_data_table),
    path('examples/sortable-table/', examples.example_sortable_table),
    path('examples/inline-form/', examples.example_inline_form),
    path('examples/search/', examples.example_search),
    path('search/api/', examples.search_api),
    path('examples/dropdown/', examples.example_dropdown),
    path('examples/tabs/', examples.example_tabs),
    path('examples/accordion/', examples.example_accordion),
    path('examples/notifications/', examples.example_notifications),
    path('users/', UserListView.as_view()),
]
"""
