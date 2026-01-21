"""CMS views for pages, blocks, and content management.

This module provides views for displaying and managing CMS content.
"""

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from core.mixins.permission_mixin import PermissionRequiredMixin
from cms.models import Page, Block, Menu
from cms.forms import PageForm, BlockForm


class PageListView(ListView):
    """List view for published pages.
    
    Displays all published pages with pagination.
    
    Example:
        # urls.py
        path('pages/', PageListView.as_view(), name='page_list'),
    """
    
    model = Page
    template_name = "cms/page_list.html"
    context_object_name = "pages"
    paginate_by = 20
    
    def get_queryset(self) -> QuerySet[Page]:
        """Get published, non-deleted pages.
        
        Returns:
            QuerySet of published pages.
        """
        return Page.objects.filter(
            is_published=True,
            is_deleted=False,
        ).select_related("author", "parent")


class PageDetailView(DetailView):
    """Detail view for a single page.
    
    Displays page content with related blocks.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/', PageDetailView.as_view(), name='page_detail'),
    """
    
    model = Page
    template_name = "cms/page_detail.html"
    context_object_name = "page"
    
    def get_queryset(self) -> QuerySet[Page]:
        """Get published, non-deleted pages with related data.
        
        Returns:
            QuerySet with prefetched relationships.
        """
        return Page.objects.filter(
            is_published=True,
            is_deleted=False,
        ).select_related("author", "parent").prefetch_related("blocks")
    
    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add blocks and breadcrumbs to context.
        
        Args:
            **kwargs: Additional context data.
            
        Returns:
            Context dictionary with page data.
        """
        context = super().get_context_data(**kwargs)
        context["blocks"] = self.object.blocks.filter(is_active=True).order_by("order")
        context["breadcrumbs"] = self.object.get_breadcrumbs()
        context["children"] = self.object.get_children()
        return context
    
    def get_template_names(self) -> list[str]:
        """Get template name, using custom template if specified.
        
        Returns:
            List of template names to try.
        """
        templates = []
        if self.object.template:
            templates.append(self.object.template)
        templates.append("cms/page_detail.html")
        return templates


class PageCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Create view for new pages.
    
    Requires authentication and cms.add_page permission.
    
    Example:
        # urls.py
        path('pages/create/', PageCreateView.as_view(), name='page_create'),
    """
    
    model = Page
    form_class = PageForm
    template_name = "cms/page_form.html"
    permission_required = "cms.add_page"
    
    def form_valid(self, form: PageForm) -> HttpResponse:
        """Set the author to current user.
        
        Args:
            form: Validated form instance.
            
        Returns:
            HttpResponse redirect to new page.
        """
        form.instance.author = self.request.user
        return super().form_valid(form)


class PageUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update view for existing pages.
    
    Requires authentication and cms.change_page permission.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/edit/', PageUpdateView.as_view(), name='page_edit'),
    """
    
    model = Page
    form_class = PageForm
    template_name = "cms/page_form.html"
    permission_required = "cms.change_page"
    
    def get_queryset(self) -> QuerySet[Page]:
        """Get non-deleted pages only.
        
        Returns:
            QuerySet excluding deleted pages.
        """
        return Page.objects.filter(is_deleted=False)


class PageDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Delete view for pages (soft delete).
    
    Requires authentication and cms.delete_page permission.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/delete/', PageDeleteView.as_view(), name='page_delete'),
    """
    
    model = Page
    template_name = "cms/page_confirm_delete.html"
    permission_required = "cms.delete_page"
    success_url = "/pages/"
    
    def get_queryset(self) -> QuerySet[Page]:
        """Get non-deleted pages only.
        
        Returns:
            QuerySet excluding deleted pages.
        """
        return Page.objects.filter(is_deleted=False)


class BlockCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Create view for content blocks.
    
    Requires authentication and cms.add_block permission.
    
    Example:
        # urls.py
        path('blocks/create/', BlockCreateView.as_view(), name='block_create'),
    """
    
    model = Block
    form_class = BlockForm
    template_name = "cms/block_form.html"
    permission_required = "cms.add_block"
    
    def get_success_url(self) -> str:
        """Return to page detail if block is associated with a page.
        
        Returns:
            URL string.
        """
        if self.object.page:
            return self.object.page.get_absolute_url()
        return "/blocks/"


class BlockUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update view for content blocks.
    
    Requires authentication and cms.change_block permission.
    
    Example:
        # urls.py
        path('blocks/<int:pk>/edit/', BlockUpdateView.as_view(), name='block_edit'),
    """
    
    model = Block
    form_class = BlockForm
    template_name = "cms/block_form.html"
    permission_required = "cms.change_block"
    
    def get_success_url(self) -> str:
        """Return to page detail if block is associated with a page.
        
        Returns:
            URL string.
        """
        if self.object.page:
            return self.object.page.get_absolute_url()
        return "/blocks/"
