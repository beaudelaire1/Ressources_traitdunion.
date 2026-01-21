# Django UI Components

Production-ready UI components for Django 4.2+ using HTMX and Alpine.js.

## Overview

This package provides a comprehensive set of reusable UI components that combine the power of server-side rendering with modern client-side interactivity. Components are built using:

- **HTMX**: For dynamic content loading and updates without full page reloads
- **Alpine.js**: For client-side interactivity and state management
- **Tailwind CSS**: For responsive, modern styling (can be replaced with Bootstrap)
- **Django Templates**: Server-side rendering with full access to Django context

## Features

- ✅ **Production-Ready**: Type-hinted, documented, and tested
- ✅ **Accessible**: ARIA attributes and keyboard navigation
- ✅ **Responsive**: Mobile-first design
- ✅ **Flexible**: Customizable templates and styling
- ✅ **Modern**: Uses latest web standards and best practices

## Installation

```bash
# The package is already part of your Django project
# Just add it to your INSTALLED_APPS
```

In your `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    'components',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'components' / 'templates',
        ],
        'APP_DIRS': True,
        # ...
    },
]
```

## Quick Start

### Base Template

Extend the base template in your views:

```html
{% extends "base/layout.html" %}

{% block page_title %}My Page{% endblock %}

{% block main_content %}
    <p>Your content here</p>
{% endblock %}
```

### Using Components in Python

```python
from components.htmx import Modal, DataTable, HTMXForm
from components.alpine import Dropdown, Tabs
from django.shortcuts import render

def my_view(request):
    # Create a modal
    modal = Modal(
        title="User Details",
        content="<p>User information here</p>",
        size="lg"
    )
    
    # Create a data table
    table = DataTable(
        columns=[
            Column("name", "Name"),
            Column("email", "Email"),
        ],
        data=User.objects.all(),
        page=1,
        per_page=20
    )
    
    return render(request, 'my_template.html', {
        'modal': modal,
        'table': table,
    })
```

In your template:

```html
{{ modal.render }}
{{ table.render }}
```

## Components Reference

### HTMX Components

#### Modal

Create modal dialogs with dynamic content:

```python
from components.htmx import Modal, ConfirmModal, FormModal

# Basic modal
modal = Modal(
    title="Information",
    content="<p>This is a modal</p>",
    size="md",  # sm, md, lg, xl, 2xl, full
    closeable=True
)

# Confirmation modal
confirm = ConfirmModal(
    title="Delete Item",
    content="Are you sure?",
    confirm_url="/api/items/123/delete/",
    danger=True
)

# Form modal
form_modal = FormModal(
    title="Edit User",
    form=UserForm(instance=user),
    form_action="/api/users/123/",
    form_method="PUT"
)
```

#### Tables

Create dynamic, sortable, filterable tables:

```python
from components.htmx import Table, DataTable, SortableTable
from components.htmx.tables import Column

# Basic table
table = Table(
    columns=[
        Column("name", "Name"),
        Column("email", "Email", sortable=False),
        Column("status", "Status"),
    ],
    data=User.objects.all()
)

# Data table with pagination
data_table = DataTable(
    columns=columns,
    data=Article.objects.all(),
    page=request.GET.get('page', 1),
    per_page=25,
    filter_url="/api/articles/",
    show_search=True
)

# Sortable table
sortable_table = SortableTable(
    columns=columns,
    data=queryset,
    sort_by="name",
    sort_direction="asc",
    sort_url="/api/items/"
)
```

#### Forms

HTMX-enabled forms with inline validation:

```python
from components.htmx import HTMXForm, InlineForm, SearchForm

# Basic HTMX form
htmx_form = HTMXForm(
    form=ContactForm(),
    action="/api/contact/",
    method="POST",
    submit_text="Send Message"
)

# Inline validation form
inline_form = InlineForm(
    form=UserForm(),
    action="/api/users/",
    validate_url="/api/validate-field/",
    validate_trigger="keyup changed delay:500ms"
)

# Search form
search = SearchForm(
    search_url="/api/search/",
    results_target="#search-results",
    placeholder="Search articles...",
    min_length=3
)
```

### Alpine.js Components

#### Dropdown

Create dropdown menus:

```python
from components.alpine import Dropdown

dropdown = Dropdown(
    component_id="user-menu",
    button_text="Actions",
    items=[
        {"label": "Edit", "url": "/edit/"},
        {"label": "Delete", "url": "/delete/"},
    ],
    position="right"  # left, right, center
)
```

#### Tabs

Create tabbed interfaces:

```python
from components.alpine import Tabs

tabs = Tabs(
    component_id="content-tabs",
    tabs=[
        {"id": "overview", "label": "Overview", "content": "<p>Overview content</p>"},
        {"id": "details", "label": "Details", "content": "<p>Details content</p>"},
    ],
    active_tab="overview"
)
```

#### Accordion

Create collapsible sections:

```python
from components.alpine import Accordion

accordion = Accordion(
    component_id="faq",
    sections=[
        {"id": "q1", "title": "Question 1?", "content": "Answer 1"},
        {"id": "q2", "title": "Question 2?", "content": "Answer 2"},
    ],
    allow_multiple=False
)
```

#### Toast Notifications

Display temporary notifications:

```python
from components.alpine import Toast

toast = Toast(
    message="Item saved successfully!",
    toast_type="success",  # success, error, warning, info
    duration=3000,
    position="top-right"
)
```

Or use JavaScript:

```javascript
showNotification('Operation successful!', 'success', 3000);
```

## Template Usage

### Including Templates Directly

```html
{% include "components/modals.html" with modal=modal %}
{% include "components/tables.html" with table=table %}
{% include "components/forms.html" with htmx_form=form %}
{% include "partials/pagination.html" with page_obj=page_obj %}
{% include "partials/filters.html" %}
```

### Navigation Component

```html
{% extends "base/layout.html" %}

{% block nav_links %}
<a href="{% url 'dashboard' %}" class="...">Dashboard</a>
<a href="{% url 'users' %}" class="...">Users</a>
{% endblock %}
```

## Views Examples

### List View with HTMX

```python
from django.views.generic import ListView
from components.htmx import DataTable
from components.htmx.tables import Column

class ArticleListView(ListView):
    model = Article
    template_name = 'articles/list.html'
    paginate_by = 25
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        table = DataTable(
            columns=[
                Column("title", "Title"),
                Column("author", "Author"),
                Column("created", "Created"),
            ],
            data=self.get_queryset(),
            page=self.request.GET.get('page', 1),
            per_page=self.paginate_by,
            filter_url=self.request.path,
        )
        
        context['table'] = table
        return context
```

### Modal Form View

```python
from django.views.generic import CreateView
from components.htmx import FormModal

class UserCreateView(CreateView):
    model = User
    form_class = UserForm
    template_name = 'users/create_modal.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        modal = FormModal(
            title="Create User",
            form=context['form'],
            form_action=self.request.path,
            submit_text="Create"
        )
        
        context['modal'] = modal
        return context
    
    def form_valid(self, form):
        if self.request.htmx:
            # Return success response for HTMX
            return HttpResponse(status=204)
        return super().form_valid(form)
```

### Search View

```python
from django.views.generic import TemplateView
from components.htmx import SearchForm

class SearchView(TemplateView):
    template_name = 'search.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        search_form = SearchForm(
            search_url="/api/search/",
            results_target="#search-results",
            placeholder="Search...",
        )
        
        context['search_form'] = search_form
        return context

def search_api(request):
    query = request.GET.get('q', '')
    results = Article.objects.filter(title__icontains=query)[:10]
    
    return render(request, 'partials/search_results.html', {
        'results': results,
    })
```

## Customization

### Custom Styling

Override the default Tailwind classes:

```python
modal = Modal(
    title="Custom Modal",
    content="...",
    css_classes="custom-modal-class"
)
```

### Custom Templates

Override the default templates by creating your own:

```
your_app/
  templates/
    components/
      modals.html       # Your custom modal template
      tables.html       # Your custom table template
```

Then specify in the component:

```python
modal = Modal(
    title="...",
    content="...",
    template_name="your_app/custom_modal.html"
)
```

## Best Practices

### 1. Use HTMX for Server-Side Operations

```python
# Good: Let server handle data fetching
data_table = DataTable(
    data=queryset,
    filter_url="/api/items/"
)
```

### 2. Use Alpine.js for Client-Side UI

```python
# Good: Use Alpine for UI state
dropdown = Dropdown(
    button_text="Menu",
    items=[...]
)
```

### 3. Always Include CSRF Tokens

The base template automatically handles this for HTMX requests.

### 4. Handle HTMX Responses

```python
def my_view(request):
    if request.htmx:
        # Return partial HTML for HTMX
        return render(request, 'partials/content.html', context)
    
    # Return full page for regular requests
    return render(request, 'full_page.html', context)
```

### 5. Use Type Hints

All components support type hints for better IDE support:

```python
from components.htmx import Modal
from typing import Any

def create_modal(title: str, content: str) -> Modal:
    return Modal(title=title, content=content)
```

## Accessibility

All components include:

- ARIA labels and roles
- Keyboard navigation support
- Screen reader friendly markup
- Focus management
- Semantic HTML

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome)

## Dependencies

- Django 4.2+
- Python 3.10+
- HTMX 1.9+ (loaded from CDN)
- Alpine.js 3.13+ (loaded from CDN)
- Tailwind CSS 3+ (loaded from CDN)

## License

MIT License - see LICENSE file

## Contributing

Contributions welcome! Please follow Django and Python best practices.
