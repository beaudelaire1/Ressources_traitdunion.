"""Views for page management with versioning.

This module provides views for page versioning and history.
"""

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import ListView, DetailView, View

from core.mixins.permission_mixin import PermissionRequiredMixin
from cms.models import Page
from cms.pages.models import PageVersion


class PageVersionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """List view for page versions.
    
    Displays version history for a specific page.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/versions/', PageVersionListView.as_view(), 
             name='page_versions'),
    """
    
    model = PageVersion
    template_name = "cms/pages/version_list.html"
    context_object_name = "versions"
    permission_required = "cms.view_page"
    paginate_by = 20
    
    def get_queryset(self) -> QuerySet[PageVersion]:
        """Get versions for the specified page.
        
        Returns:
            QuerySet of page versions.
        """
        self.page = get_object_or_404(
            Page, slug=self.kwargs["slug"], is_deleted=False
        )
        return PageVersion.objects.filter(page=self.page).select_related(
            "created_by"
        )
    
    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add page to context.
        
        Args:
            **kwargs: Additional context data.
            
        Returns:
            Context dictionary.
        """
        context = super().get_context_data(**kwargs)
        context["page"] = self.page
        return context


class PageVersionDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """Detail view for a specific page version.
    
    Displays content of a specific version.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/versions/<int:pk>/', 
             PageVersionDetailView.as_view(), name='page_version_detail'),
    """
    
    model = PageVersion
    template_name = "cms/pages/version_detail.html"
    context_object_name = "version"
    permission_required = "cms.view_page"
    
    def get_queryset(self) -> QuerySet[PageVersion]:
        """Get versions with related data.
        
        Returns:
            QuerySet with optimized queries.
        """
        return PageVersion.objects.select_related("page", "created_by")


class PageVersionRestoreView(
    LoginRequiredMixin, PermissionRequiredMixin, View
):
    """View to restore a page to a specific version.
    
    Requires cms.change_page permission.
    
    Example:
        # urls.py
        path('pages/<slug:slug>/versions/<int:pk>/restore/', 
             PageVersionRestoreView.as_view(), name='page_version_restore'),
    """
    
    permission_required = "cms.change_page"
    
    def post(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        """Restore page to specified version.
        
        Args:
            request: HTTP request.
            *args: Additional positional arguments.
            **kwargs: Additional keyword arguments.
            
        Returns:
            Redirect to page detail.
        """
        version = get_object_or_404(PageVersion, pk=kwargs["pk"])
        
        # Restore the version
        version.restore()
        
        # Create a new version entry for the restoration
        PageVersion.create_version(
            page=version.page,
            user=request.user,
            change_message=f"Restored to version {version.version_number}",
        )
        
        return HttpResponseRedirect(version.page.get_absolute_url())
