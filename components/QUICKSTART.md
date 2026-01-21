# Components Quick Start Guide

## Installation

1. Add to `settings.py`:
```python
INSTALLED_APPS = [
    'components',
]

TEMPLATES = [
    {
        'DIRS': [BASE_DIR / 'components' / 'templates'],
    },
]
```

## Quick Examples

### Modal
```python
from components import Modal

modal = Modal(
    title="Info",
    content="<p>Hello!</p>"
)
```

### Table
```python
from components import DataTable
from components.htmx.tables import Column

table = DataTable(
    columns=[
        Column("name", "Name"),
        Column("email", "Email"),
    ],
    data=User.objects.all(),
    page=1,
    per_page=20
)
```

### Form
```python
from components import HTMXForm

form = HTMXForm(
    form=MyForm(),
    action="/submit/",
    method="POST"
)
```

### Template
```html
{% extends "base/layout.html" %}

{% block main_content %}
    {{ table.render }}
{% endblock %}
```

## Component Reference

| Component | Module | Use Case |
|-----------|--------|----------|
| Modal | `components.htmx` | Dialogs, alerts |
| ConfirmModal | `components.htmx` | Confirmations |
| FormModal | `components.htmx` | Form dialogs |
| Table | `components.htmx` | Data tables |
| DataTable | `components.htmx` | Paginated tables |
| SortableTable | `components.htmx` | Sortable tables |
| HTMXForm | `components.htmx` | HTMX forms |
| InlineForm | `components.htmx` | Validated forms |
| SearchForm | `components.htmx` | Live search |
| Dropdown | `components.alpine` | Menus |
| Tabs | `components.alpine` | Tab navigation |
| Accordion | `components.alpine` | FAQ, collapsible |
| Toast | `components.alpine` | Notifications |

## Templates

| Template | Path | Purpose |
|----------|------|---------|
| Base | `base/base.html` | Root template |
| Layout | `base/layout.html` | Page layout |
| Modals | `components/modals.html` | Modal markup |
| Tables | `components/tables.html` | Table markup |
| Forms | `components/forms.html` | Form markup |
| Navigation | `components/navigation.html` | Nav bar |
| Pagination | `partials/pagination.html` | Page controls |
| Filters | `partials/filters.html` | Filter UI |

## CDN Requirements

Already included in `base/base.html`:
- HTMX 1.9.10
- Alpine.js 3.13.5
- Tailwind CSS 3.x

## More Examples

See `components/EXAMPLES.py` for 14 complete examples!
