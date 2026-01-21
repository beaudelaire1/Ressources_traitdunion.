"""Example usage of the core module components.

This file demonstrates how to use various components from the core module
in a real Django application.

NOTE: This is for demonstration purposes only. These examples assume
you have a Django project set up with appropriate models, forms, and templates.
"""

# ============================================================================
# EXAMPLE 1: Complete Model with All Features
# ============================================================================

from django.db import models
from core.models import TimeStampedModel, SoftDeleteModel
from core.models.mixins import PublishableMixin, SEOMixin
from core.managers import SoftDeleteManager


class Article(TimeStampedModel, SoftDeleteModel, PublishableMixin, SEOMixin):
    """Article model with timestamps, soft delete, publishing, and SEO."""
    
    author = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    category = models.ForeignKey('Category', on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    featured_image = models.ImageField(upload_to='articles/', blank=True)
    
    objects = SoftDeleteManager()
    
    class Meta:
        ordering = ['-created_at']
        
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('article-detail', kwargs={'slug': self.slug})
    
    def __str__(self):
        return self.title


# ============================================================================
# EXAMPLE 2: HTMX-Ready Views
# ============================================================================

from core.views import HTMXListView, HTMXCreateView, HTMXUpdateView
from .forms import ArticleForm


class ArticleListView(HTMXListView):
    """List view with infinite scroll via HTMX."""
    
    model = Article
    template_name = "articles/list.html"
    htmx_template_name = "articles/list_partial.html"
    paginate_by = 10
    
    def get_queryset(self):
        # Only published articles
        return super().get_queryset().filter(
            is_published=True,
            is_active=True,
        )


class ArticleCreateView(HTMXCreateView):
    """Create view with HTMX modal support."""
    
    model = Article
    form_class = ArticleForm
    template_name = "articles/form.html"
    htmx_template_name = "articles/form_partial.html"
    success_message = "Article created successfully!"
    htmx_trigger_event = "articleCreated"
    
    def form_valid(self, form):
        # Set author to current user
        form.instance.author = self.request.user
        return super().form_valid(form)


# ============================================================================
# EXAMPLE 3: Enhanced Views with Search and Filters
# ============================================================================

from core.views import EnhancedListView, EnhancedUpdateView


class ArticleSearchView(EnhancedListView):
    """Advanced article search with filters."""
    
    model = Article
    template_name = "articles/search.html"
    search_fields = ['title', 'content', 'author__username']
    filter_fields = {
        'category': 'category__slug',
        'author': 'author__username',
        'published': 'is_published',
    }
    default_ordering = ['-created_at', '-published_at']
    paginate_by = 20


class ArticleUpdateView(EnhancedUpdateView):
    """Update view with ownership checking."""
    
    model = Article
    form_class = ArticleForm
    template_name = "articles/form.html"
    success_message = "Article updated successfully!"
    check_ownership = True
    user_field = 'author'  # Check author field for ownership


# ============================================================================
# EXAMPLE 4: AJAX Form Handling
# ============================================================================

from core.mixins import AjaxFormMixin
from django.views.generic import CreateView


class ArticleQuickCreateView(AjaxFormMixin, CreateView):
    """Quick create via AJAX for admin panel."""
    
    model = Article
    fields = ['title', 'content', 'category']
    ajax_success_message = "Article created successfully!"
    
    def get_ajax_success_data(self, form):
        data = super().get_ajax_success_data(form)
        data.update({
            'article_id': self.object.pk,
            'article_title': self.object.title,
            'article_url': self.object.get_absolute_url(),
        })
        return data


# ============================================================================
# EXAMPLE 5: Permission-Protected Views
# ============================================================================

from core.mixins import PermissionRequiredMixin


class ArticleAdminListView(PermissionRequiredMixin, HTMXListView):
    """Admin view requiring specific permissions."""
    
    model = Article
    template_name = "articles/admin_list.html"
    permission_required = [
        'articles.view_article',
        'articles.change_article',
    ]
    permission_type = 'any'  # User needs at least one permission


class ArticleEditView(PermissionRequiredMixin, EnhancedUpdateView):
    """Edit view with object-level permissions."""
    
    model = Article
    form_class = ArticleForm
    permission_required = 'articles.change_article'
    check_object_permission = True
    
    def has_object_permission(self, obj):
        # Allow author or staff to edit
        return (
            obj.author == self.request.user or
            self.request.user.is_staff
        )


# ============================================================================
# EXAMPLE 6: Function-Based Views with Decorators
# ============================================================================

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from core.decorators import (
    ajax_required,
    htmx_required,
    rate_limit,
    object_permission_required,
)


@ajax_required
@rate_limit(key='article_vote', rate=10, period=60)
def vote_article(request, pk):
    """Vote on an article (AJAX only, rate limited)."""
    article = get_object_or_404(Article, pk=pk)
    
    # Process vote
    vote = request.POST.get('vote')
    # ... voting logic ...
    
    return JsonResponse({
        'success': True,
        'votes': article.votes.count(),
    })


@htmx_required
def article_preview(request, pk):
    """Preview article partial via HTMX."""
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'articles/preview.html', {'article': article})


def get_article_obj(request, pk):
    """Helper to get article for permission decorator."""
    return get_object_or_404(Article, pk=pk)


@object_permission_required('articles.delete_article', get_article_obj)
def delete_article(request, pk):
    """Delete article with object-level permission check."""
    article = get_article_obj(request, pk)
    article.delete()
    return JsonResponse({'success': True})


# ============================================================================
# EXAMPLE 7: URL Configuration
# ============================================================================

"""
# In urls.py:

from django.urls import path
from . import views

urlpatterns = [
    # HTMX views
    path('articles/', views.ArticleListView.as_view(), name='article-list'),
    path('articles/create/', views.ArticleCreateView.as_view(), name='article-create'),
    path('articles/<int:pk>/edit/', views.ArticleUpdateView.as_view(), name='article-update'),
    
    # Search and filters
    path('articles/search/', views.ArticleSearchView.as_view(), name='article-search'),
    
    # AJAX endpoints
    path('articles/quick-create/', views.ArticleQuickCreateView.as_view(), name='article-quick-create'),
    path('articles/<int:pk>/vote/', views.vote_article, name='article-vote'),
    path('articles/<int:pk>/preview/', views.article_preview, name='article-preview'),
    
    # Admin views
    path('admin/articles/', views.ArticleAdminListView.as_view(), name='admin-article-list'),
    path('admin/articles/<int:pk>/edit/', views.ArticleEditView.as_view(), name='admin-article-edit'),
]
"""


# ============================================================================
# EXAMPLE 8: Middleware Configuration
# ============================================================================

"""
# In settings.py:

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

# Middleware configuration
SLOW_REQUEST_THRESHOLD = 1.0  # Log requests slower than 1 second
USER_ACTIVITY_UPDATE_INTERVAL = 300  # Update activity every 5 minutes

SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'X-XSS-Protection': '1; mode=block',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
}
"""


# ============================================================================
# EXAMPLE 9: Template Examples
# ============================================================================

"""
<!-- articles/list.html - Full page template -->
{% extends "base.html" %}

{% block content %}
<div class="container">
    <h1>Articles</h1>
    
    <div id="article-list">
        {% include "articles/list_partial.html" %}
    </div>
    
    {% if page_obj.has_next %}
    <div hx-get="?page={{ page_obj.next_page_number }}"
         hx-trigger="revealed"
         hx-target="#article-list"
         hx-swap="beforeend">
        <div class="text-center">Loading more...</div>
    </div>
    {% endif %}
</div>
{% endblock %}


<!-- articles/list_partial.html - HTMX partial -->
{% for article in object_list %}
<article class="article-item">
    <h3>{{ article.title }}</h3>
    <p>{{ article.content|truncatewords:30 }}</p>
    <div class="meta">
        By {{ article.author }} on {{ article.created_at|date:"M d, Y" }}
    </div>
</article>
{% endfor %}


<!-- articles/form.html - HTMX form modal -->
<div class="modal" id="article-form-modal">
    <div class="modal-content">
        <h2>Create Article</h2>
        <form hx-post="{% url 'article-create' %}"
              hx-target="#article-list"
              hx-swap="afterbegin">
            {% csrf_token %}
            {{ form.as_p }}
            <button type="submit">Create</button>
        </form>
    </div>
</div>
"""


# ============================================================================
# EXAMPLE 10: JavaScript Integration
# ============================================================================

"""
// HTMX event handling
document.body.addEventListener('articleCreated', function(event) {
    // Close modal
    document.getElementById('article-form-modal').style.display = 'none';
    
    // Show success message
    showNotification('Article created successfully!');
    
    // Refresh list
    htmx.ajax('GET', '/articles/', {target: '#article-list'});
});

// AJAX form submission
$('#article-quick-create').submit(function(e) {
    e.preventDefault();
    
    $.ajax({
        url: $(this).attr('action'),
        method: 'POST',
        data: $(this).serialize(),
        success: function(data) {
            if (data.success) {
                alert(data.message);
                window.location.href = data.article_url;
            }
        },
        error: function(xhr) {
            var errors = xhr.responseJSON.errors;
            displayFormErrors(errors);
        }
    });
});
"""
