"""Views for contact and lead management.

This module provides views for CRM contacts and leads.
"""

from typing import Any

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet, Count
from django.http import HttpResponse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from core.mixins.permission_mixin import PermissionRequiredMixin
from crm.contacts.models import Contact, Lead, ContactNote
from crm.contacts.forms import ContactForm, LeadForm, ContactNoteForm


class ContactListView(LoginRequiredMixin, ListView):
    """List view for contacts."""
    
    model = Contact
    template_name = "crm/contacts/contact_list.html"
    context_object_name = "contacts"
    paginate_by = 25
    
    def get_queryset(self) -> QuerySet[Contact]:
        """Get active contacts with related data."""
        return Contact.objects.active().select_related("company", "owner")


class ContactDetailView(LoginRequiredMixin, DetailView):
    """Detail view for a contact."""
    
    model = Contact
    template_name = "crm/contacts/contact_detail.html"
    context_object_name = "contact"
    
    def get_queryset(self) -> QuerySet[Contact]:
        """Get non-deleted contacts with related data."""
        return Contact.objects.filter(is_deleted=False).select_related(
            "company", "owner"
        ).prefetch_related("activities", "tasks", "notes")
    
    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add related data to context."""
        context = super().get_context_data(**kwargs)
        context["activities"] = self.object.activities.all()[:10]
        context["tasks"] = self.object.tasks.filter(is_completed=False)[:10]
        context["notes"] = self.object.notes.all()
        return context


class ContactCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Create view for contacts."""
    
    model = Contact
    form_class = ContactForm
    template_name = "crm/contacts/contact_form.html"
    permission_required = "crm.add_contact"
    
    def form_valid(self, form: ContactForm) -> HttpResponse:
        """Set owner to current user."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ContactUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update view for contacts."""
    
    model = Contact
    form_class = ContactForm
    template_name = "crm/contacts/contact_form.html"
    permission_required = "crm.change_contact"


class ContactDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Delete view for contacts."""
    
    model = Contact
    template_name = "crm/contacts/contact_confirm_delete.html"
    permission_required = "crm.delete_contact"
    success_url = "/crm/contacts/"


class LeadListView(LoginRequiredMixin, ListView):
    """List view for leads."""
    
    model = Lead
    template_name = "crm/contacts/lead_list.html"
    context_object_name = "leads"
    paginate_by = 25
    
    def get_queryset(self) -> QuerySet[Lead]:
        """Get non-deleted leads with related data."""
        return Lead.objects.filter(is_deleted=False).select_related(
            "contact", "assigned_to"
        )


class LeadDetailView(LoginRequiredMixin, DetailView):
    """Detail view for a lead."""
    
    model = Lead
    template_name = "crm/contacts/lead_detail.html"
    context_object_name = "lead"
    
    def get_queryset(self) -> QuerySet[Lead]:
        """Get non-deleted leads with related data."""
        return Lead.objects.filter(is_deleted=False).select_related(
            "contact__company", "assigned_to"
        )


class LeadCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Create view for leads."""
    
    model = Lead
    form_class = LeadForm
    template_name = "crm/contacts/lead_form.html"
    permission_required = "crm.add_lead"


class LeadUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update view for leads."""
    
    model = Lead
    form_class = LeadForm
    template_name = "crm/contacts/lead_form.html"
    permission_required = "crm.change_lead"
