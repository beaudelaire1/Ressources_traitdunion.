# CMS Module

A comprehensive Content Management System module for Django applications with support for dynamic pages, content blocks, menus, and media management.

## Features

- **Page Management**: Create and manage web pages with hierarchical structure
- **Content Blocks**: Reusable content blocks that can be embedded in pages
- **Menu System**: Dynamic navigation menus with nested items
- **Media Library**: Organized media management with galleries
- **Versioning**: Track and restore page versions
- **SEO**: Built-in SEO fields for meta tags
- **Publishing**: Draft/publish workflow with scheduled publishing
- **Soft Delete**: Recoverable deletion of pages

## Installation

1. Add the CMS app to your `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    'cms',
    'cms.pages',
    'cms.media',
]
```

2. Run migrations:

```bash
python manage.py makemigrations cms
python manage.py migrate cms
```

## Quick Start

### Creating a Page

```python
from cms.models import Page

# Create a new page
page = Page.objects.create(
    title="About Us",
    slug="about",
    content="<h1>Welcome to our company</h1><p>We are...</p>",
    author=request.user,
)

# Publish the page
page.publish()
```

### Adding Content Blocks

```python
from cms.models import Block

# Create a reusable content block
block = Block.objects.create(
    title="Welcome Message",
    content="<p>Welcome to our website!</p>",
    block_type="text",
    page=page,
    order=1,
)
```

### Creating a Menu

```python
from cms.models import Menu, MenuItem

# Create a menu
menu = Menu.objects.create(
    name="Main Navigation",
    slug="main-nav",
    location="header",
)

# Add menu items
MenuItem.objects.create(
    menu=menu,
    title="Home",
    url="/",
    order=1,
)

MenuItem.objects.create(
    menu=menu,
    title="About",
    page=page,
    order=2,
)
```

### Using Versioning

```python
from cms.pages.models import PageVersion

# Create a version when saving
version = PageVersion.create_version(
    page=page,
    user=request.user,
    change_message="Updated content section",
)

# View version history
versions = page.versions.all()

# Restore a previous version
previous_version = page.versions.order_by('-version_number')[1]
previous_version.restore()
```

### Media Management

```python
from cms.media.models import Media
from cms.media.gallery import Gallery, GalleryImage

# Upload media
media = Media.objects.create(
    title="Product Photo",
    file=uploaded_file,
    uploaded_by=request.user,
    alt_text="Blue widget",
)

# Create a gallery
gallery = Gallery.objects.create(
    title="Product Gallery",
    description="2024 product photos",
)
gallery.publish()

# Add images to gallery
GalleryImage.objects.create(
    gallery=gallery,
    media=media,
    caption="Main product view",
    order=1,
)
```

## Views

### Using CMS Views

```python
# urls.py
from django.urls import path
from cms.views import (
    PageListView,
    PageDetailView,
    PageCreateView,
    PageUpdateView,
    PageDeleteView,
)

urlpatterns = [
    path('pages/', PageListView.as_view(), name='page_list'),
    path('pages/<slug:slug>/', PageDetailView.as_view(), name='page_detail'),
    path('pages/create/', PageCreateView.as_view(), name='page_create'),
    path('pages/<slug:slug>/edit/', PageUpdateView.as_view(), name='page_edit'),
    path('pages/<slug:slug>/delete/', PageDeleteView.as_view(), name='page_delete'),
]
```

## Forms

### Using CMS Forms

```python
from cms.forms import PageForm, BlockForm

# In a view
def create_page(request):
    if request.method == 'POST':
        form = PageForm(request.POST)
        if form.is_valid():
            page = form.save(commit=False)
            page.author = request.user
            page.save()
            return redirect('cms:page_detail', slug=page.slug)
    else:
        form = PageForm()
    return render(request, 'cms/page_form.html', {'form': form})
```

## Admin Interface

The CMS module provides comprehensive Django admin integration:

- **Page Admin**: Manage pages with inline blocks, status badges, bulk actions
- **Block Admin**: Manage content blocks with type filtering
- **Menu Admin**: Manage menus with inline menu items
- **Media Admin**: Manage uploaded files with metadata
- **Gallery Admin**: Organize media into galleries

## Templates

### Rendering Pages

```django
{# page_detail.html #}
{% extends "base.html" %}

{% block content %}
    <article>
        <h1>{{ page.title }}</h1>
        
        {# Breadcrumbs #}
        <nav>
            {% for crumb in breadcrumbs %}
                <a href="{{ crumb.get_absolute_url }}">{{ crumb.title }}</a>
                {% if not forloop.last %} / {% endif %}
            {% endfor %}
        </nav>
        
        {# Main content #}
        <div class="content">
            {{ page.content|safe }}
        </div>
        
        {# Content blocks #}
        {% for block in blocks %}
            <div class="block block-{{ block.block_type }}">
                <h2>{{ block.title }}</h2>
                {{ block.content|safe }}
            </div>
        {% endfor %}
        
        {# Child pages #}
        {% if children %}
            <ul>
                {% for child in children %}
                    <li><a href="{{ child.get_absolute_url }}">{{ child.title }}</a></li>
                {% endfor %}
            </ul>
        {% endif %}
    </article>
{% endblock %}
```

### Rendering Menus

```django
{# menu.html #}
{% load cms_tags %}

<nav>
    <ul>
        {% for item in menu.items.all %}
            <li class="{{ item.css_class }}">
                <a href="{{ item.get_url }}" 
                   {% if item.open_in_new_tab %}target="_blank"{% endif %}>
                    {{ item.title }}
                </a>
                
                {# Nested items #}
                {% if item.get_children %}
                    <ul>
                        {% for child in item.get_children %}
                            <li><a href="{{ child.get_url }}">{{ child.title }}</a></li>
                        {% endfor %}
                    </ul>
                {% endif %}
            </li>
        {% endfor %}
    </ul>
</nav>
```

### Dynamic Fields

```django
{% load templates %}

{# Check if field exists #}
{% if page|has_dynamic_field:"hero_image" %}
    <img src="{% render_dynamic_field page "hero_image" %}" alt="{{ page.title }}">
{% endif %}

{# Render field value #}
<div class="subtitle">
    {% render_dynamic_field page "subtitle" %}
</div>
```

## Models Reference

### Page
- Hierarchical page structure with parent/child relationships
- Publishing workflow (draft/published)
- SEO metadata
- Custom templates
- Versioning support

### Block
- Reusable content blocks
- Multiple block types (text, HTML, image, video, etc.)
- Orderable within pages
- Unique identifiers for template access

### Menu & MenuItem
- Navigation menu management
- Nested menu items
- Link to pages or custom URLs
- Location-based menus (header, footer, etc.)

### Media
- File upload management
- Automatic type detection
- Metadata (title, alt text, caption, tags)
- Multiple media types (image, document, video, audio)

### Gallery
- Organize media into collections
- Cover images
- Publishing workflow

## Permissions

The CMS module defines the following permissions:

- `cms.add_page`: Create pages
- `cms.change_page`: Edit pages
- `cms.delete_page`: Delete pages
- `cms.view_page`: View pages
- `cms.add_block`: Create blocks
- `cms.change_block`: Edit blocks
- `cms.delete_block`: Delete blocks

Use these with the `PermissionRequiredMixin`:

```python
from core.mixins.permission_mixin import PermissionRequiredMixin

class PageUpdateView(PermissionRequiredMixin, UpdateView):
    model = Page
    permission_required = 'cms.change_page'
```

## Best Practices

1. **Always version important pages**: Use `PageVersion.create_version()` when making significant changes
2. **Use slugs for URLs**: Slugs are automatically generated from titles
3. **Leverage soft delete**: Pages are soft-deleted by default for easy recovery
4. **Optimize queries**: Use `select_related()` and `prefetch_related()` for pages with relationships
5. **Set proper permissions**: Use permission mixins to control access to CMS operations
6. **Use blocks for reusable content**: Content blocks can be reused across multiple pages
7. **Organize media**: Use galleries to keep media organized and accessible

## Contributing

Contributions are welcome! Please ensure all code includes:
- Type hints
- Google-style docstrings
- Unit tests
- Documentation updates

## License

See the main project LICENSE file.
