# Core Module Documentation

A comprehensive Django package providing reusable models, views, mixins, middleware, decorators, and managers for Django 4.2+ applications.

## Features

### 📦 Abstract Models
- **TimeStampedModel**: Automatic created_at/updated_at timestamps
- **SoftDeleteModel**: Soft deletion with recovery
- **SlugModel**: Automatic slug generation from titles

### 🎨 Model Mixins
- **ActivatableMixin**: Enable/disable objects
- **PublishableMixin**: Publishing with scheduling
- **OrderableMixin**: Custom ordering
- **SEOMixin**: SEO meta fields

### 🌐 Views
- **HTMX Views**: ListView, CreateView, UpdateView, DeleteView, FormView
- **Enhanced Views**: With search, filtering, ownership checking

### 🔧 View Mixins
- **HTMXResponseMixin**: Auto partial template rendering
- **AjaxFormMixin**: JSON responses for AJAX forms
- **PermissionMixin**: Advanced permission checking

### 🎯 Decorators
- **@ajax_required**: Require AJAX requests
- **@htmx_required**: Require HTMX requests
- **@anonymous_required**: Block authenticated users
- **@rate_limit**: Rate limiting
- **@object_permission_required**: Object-level permissions

### 🛠️ Middleware
- **RequestTimingMiddleware**: Performance monitoring
- **SecurityHeadersMiddleware**: Security headers
- **RequestLoggingMiddleware**: Request/response logging
- **UserActivityMiddleware**: Track user activity

### 📊 Managers
- **SoftDeleteManager**: Query soft-deleted objects

## Installation

```python
# Add to your Django project
# The core module should be in your project root

# In settings.py, no installation needed if in same project
```

## Usage Examples

### 1. TimeStamped and Soft Delete Model

```python
from django.db import models
from core.models import TimeStampedModel, SoftDeleteModel
from core.managers import SoftDeleteManager

class Article(TimeStampedModel, SoftDeleteModel):
    title = models.CharField(max_length=200)
    content = models.TextField()
    
    objects = SoftDeleteManager()
    
    class Meta:
        ordering = ['-created_at']

# Usage
article = Article.objects.create(title="My Article", content="...")
print(article.created_at)  # Auto-populated

# Soft delete
article.delete()

# Query non-deleted
Article.objects.all()  # Excludes deleted

# Query all including deleted
Article.all_objects.all()

# Query only deleted
Article.all_objects.dead()

# Restore
article.restore()
```

### 2. Slug Model

```python
from core.models import SlugModel

class BlogPost(SlugModel):
    # title and slug are inherited
    content = models.TextField()

# Usage
post = BlogPost.objects.create(title="My Great Post")
print(post.slug)  # "my-great-post"

# Duplicate titles get numbered
post2 = BlogPost.objects.create(title="My Great Post")
print(post2.slug)  # "my-great-post-1"
```

### 3. HTMX ListView

```python
from core.views import HTMXListView
from .models import Article

class ArticleListView(HTMXListView):
    model = Article
    template_name = "articles/list.html"
    htmx_template_name = "articles/list_partial.html"
    paginate_by = 10
```

**Template (articles/list.html):**
```html
{% extends "base.html" %}

{% block content %}
<div id="article-list">
    {% include "articles/list_partial.html" %}
</div>

{% if page_obj.has_next %}
<div hx-get="?page={{ page_obj.next_page_number }}"
     hx-trigger="revealed"
     hx-swap="afterend">
    Loading more...
</div>
{% endif %}
{% endblock %}
```

**Partial Template (articles/list_partial.html):**
```html
{% for article in object_list %}
<div class="article-item">
    <h3>{{ article.title }}</h3>
    <p>{{ article.content|truncatewords:30 }}</p>
</div>
{% endfor %}
```

### 4. HTMX Create/Update Views

```python
from core.views import HTMXCreateView, HTMXUpdateView
from .models import Article
from .forms import ArticleForm

class ArticleCreateView(HTMXCreateView):
    model = Article
    form_class = ArticleForm
    template_name = "articles/form.html"
    htmx_template_name = "articles/form_partial.html"
    success_message = "Article created successfully!"
    htmx_trigger_event = "articleCreated"

class ArticleUpdateView(HTMXUpdateView):
    model = Article
    form_class = ArticleForm
    template_name = "articles/form.html"
    htmx_template_name = "articles/form_partial.html"
    success_message = "Article updated!"
```

**In-place editing:**
```html
<div hx-get="{% url 'article-update' article.pk %}"
     hx-target="this"
     hx-swap="outerHTML">
    <h3>{{ article.title }}</h3>
    <button>Edit</button>
</div>
```

### 5. Enhanced ListView with Search and Filters

```python
from core.views import EnhancedListView

class ArticleListView(EnhancedListView):
    model = Article
    template_name = "articles/list.html"
    search_fields = ['title', 'content', 'author__username']
    filter_fields = {
        'category': 'category__slug',
        'status': 'status',
    }
    default_ordering = ['-created_at']
    paginate_by = 20
```

**URL Examples:**
```
/articles/?search=django
/articles/?category=tutorials&status=published
/articles/?search=python&category=tutorials
```

### 6. AJAX Form Handling

```python
from core.mixins import AjaxFormMixin
from django.views.generic import CreateView

class ArticleCreateView(AjaxFormMixin, CreateView):
    model = Article
    form_class = ArticleForm
    ajax_success_message = "Article created successfully!"
    
    def get_ajax_success_data(self, form):
        data = super().get_ajax_success_data(form)
        data['article_id'] = self.object.id
        data['article_url'] = self.object.get_absolute_url()
        return data
```

**JavaScript:**
```javascript
$('#article-form').submit(function(e) {
    e.preventDefault();
    $.ajax({
        url: $(this).attr('action'),
        method: 'POST',
        data: $(this).serialize(),
        success: function(data) {
            if (data.success) {
                alert(data.message);
                window.location.href = data.redirect_url;
            }
        },
        error: function(xhr) {
            var data = xhr.responseJSON;
            displayErrors(data.errors);
        }
    });
});
```

### 7. Permission Checking

```python
from core.mixins import PermissionRequiredMixin
from core.decorators import object_permission_required
from django.views.generic import UpdateView

class ArticleUpdateView(PermissionRequiredMixin, UpdateView):
    model = Article
    permission_required = 'articles.change_article'
    check_object_permission = True
    
    def has_object_permission(self, obj):
        # Only author or staff can edit
        return obj.author == self.request.user or self.request.user.is_staff

# Or as a decorator
def get_article(request, article_id):
    return get_object_or_404(Article, pk=article_id)

@object_permission_required('articles.change_article', get_article)
def edit_article(request, article_id):
    article = get_article(request, article_id)
    # Handle editing
```

### 8. Decorators

```python
from core.decorators import (
    ajax_required,
    htmx_required,
    rate_limit,
    anonymous_required,
)

@ajax_required
def load_more_articles(request):
    articles = Article.objects.all()[:10]
    return JsonResponse({'articles': list(articles.values())})

@htmx_required
def article_partial(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'article_partial.html', {'article': article})

@rate_limit(key='api', rate=100, period=60)
def api_endpoint(request):
    return JsonResponse({'status': 'ok'})

@anonymous_required(redirect_to='dashboard')
def register(request):
    # Only non-authenticated users can access
    pass
```

### 9. Middleware

**In settings.py:**
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'core.middleware.RequestTimingMiddleware',
    'core.middleware.SecurityHeadersMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'core.middleware.UserActivityMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'core.middleware.RequestLoggingMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Optional configuration
SLOW_REQUEST_THRESHOLD = 1.0  # seconds
USER_ACTIVITY_UPDATE_INTERVAL = 300  # seconds

SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'X-XSS-Protection': '1; mode=block',
}
```

### 10. Model Mixins

```python
from core.models import (
    TimeStampedModel,
    ActivatableMixin,
    PublishableMixin,
    OrderableMixin,
    SEOMixin,
)

class Article(TimeStampedModel, ActivatableMixin, PublishableMixin, SEOMixin):
    title = models.CharField(max_length=200)
    content = models.TextField()
    
    class Meta:
        ordering = ['-created_at']

# Usage
article = Article.objects.create(title="My Article")

# Activation
article.deactivate()
Article.objects.filter(is_active=True)  # Active only

# Publishing
article.publish()  # Publish immediately
article.is_currently_published()  # Check status

# Schedule publishing
from datetime import timedelta
from django.utils import timezone
article.published_at = timezone.now() + timedelta(days=7)
article.is_published = True
article.save()

# SEO
article.meta_title = "10 Django Tips for Beginners"
article.meta_description = "Learn essential Django tips..."
article.meta_keywords = "django, python, web development"
article.save()

print(article.get_meta_title())
print(article.get_meta_keywords_list())
```

## Type Hints

All code includes Python 3.10+ type hints for better IDE support and type checking:

```python
from typing import Any
from django.db.models import QuerySet
from django.http import HttpResponse

def get_queryset(self) -> QuerySet:
    """Get filtered queryset."""
    return super().get_queryset()

def form_valid(self, form) -> HttpResponse:
    """Handle valid form."""
    return super().form_valid(form)
```

## PEP 8 Compliance

All code follows PEP 8 style guidelines:
- 4-space indentation
- Max line length: 88 characters (Black style)
- Google-style docstrings
- Proper imports ordering

## Django 4.2+ Compatibility

All code is fully compatible with Django 4.2 and later versions:
- Uses modern class-based views
- Compatible with new type hints
- Follows Django best practices
- No deprecated features

## Testing

Example test for soft delete functionality:

```python
from django.test import TestCase
from .models import Article

class ArticleTests(TestCase):
    def test_soft_delete(self):
        article = Article.objects.create(title="Test")
        article.delete()
        
        # Should not appear in default queryset
        self.assertEqual(Article.objects.count(), 0)
        
        # Should appear in all_objects
        self.assertEqual(Article.all_objects.count(), 1)
        
        # Restore
        article.restore()
        self.assertEqual(Article.objects.count(), 1)
        self.assertFalse(article.is_deleted)
```

## Contributing

When extending this core module:
1. Follow the existing code style
2. Add comprehensive docstrings
3. Include type hints
4. Add usage examples
5. Write tests for new features

## License

This core module is part of the Ressources Trait d'Union project.
