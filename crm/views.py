"""CRM views for companies, activities, and tasks.

This module provides views for core CRM functionality.
"""

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.views.generic import ListView, DetailView, CreateView, UpdateView

from core.mixins.permission_mixin import PermissionRequiredMixin
from crm.models import Company, Activity, Task
from crm.forms import CompanyForm, ActivityForm, TaskForm


class CompanyListView(LoginRequiredMixin, ListView):
    """List view for companies."""
    
    model = Company
    template_name = "crm/company_list.html"
    context_object_name = "companies"
    paginate_by = 25
    
    def get_queryset(self) -> QuerySet[Company]:
        """Get non-deleted companies."""
        return Company.objects.filter(is_deleted=False).select_related("owner")


class CompanyDetailView(LoginRequiredMixin, DetailView):
    """Detail view for a company."""
    
    model = Company
    template_name = "crm/company_detail.html"
    context_object_name = "company"
    
    def get_queryset(self) -> QuerySet[Company]:
        """Get non-deleted companies with related data."""
        return Company.objects.filter(is_deleted=False).prefetch_related(
            "contacts", "activities", "deals"
        )


class CompanyCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Create view for companies."""
    
    model = Company
    form_class = CompanyForm
    template_name = "crm/company_form.html"
    permission_required = "crm.add_company"


class CompanyUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update view for companies."""
    
    model = Company
    form_class = CompanyForm
    template_name = "crm/company_form.html"
    permission_required = "crm.change_company"


class ActivityListView(LoginRequiredMixin, ListView):
    """List view for activities."""
    
    model = Activity
    template_name = "crm/activity_list.html"
    context_object_name = "activities"
    paginate_by = 50
    
    def get_queryset(self) -> QuerySet[Activity]:
        """Get activities with related data."""
        return Activity.objects.select_related("user", "contact", "company")


class TaskListView(LoginRequiredMixin, ListView):
    """List view for tasks."""
    
    model = Task
    template_name = "crm/task_list.html"
    context_object_name = "tasks"
    paginate_by = 50
    
    def get_queryset(self) -> QuerySet[Task]:
        """Get user's tasks."""
        return Task.objects.filter(
            assigned_to=self.request.user
        ).select_related("contact", "company")
