"""Django admin configuration for CRM models."""

from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html

from crm.models import Company, Activity, Task
from crm.contacts.models import Contact, Lead, ContactNote
from crm.pipeline.models import Pipeline, DealStage, Deal


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """Admin interface for Company model."""
    
    list_display = ["name", "industry", "size", "owner", "contact_count", "created_at"]
    list_filter = ["industry", "size", "is_deleted", "created_at"]
    search_fields = ["name", "website", "notes"]
    readonly_fields = ["created_at", "updated_at"]
    
    fieldsets = (
        ("Basic Information", {
            "fields": ("name", "website", "industry", "size", "owner"),
        }),
        ("Contact Information", {
            "fields": ("phone", "address", "city", "state", "postal_code", "country"),
        }),
        ("Additional", {
            "fields": ("notes", "created_at", "updated_at"),
        }),
    )


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    """Admin interface for Contact model."""
    
    list_display = ["full_name", "email", "company", "title", "owner", "is_active"]
    list_filter = ["is_active", "is_deleted", "company", "created_at"]
    search_fields = ["first_name", "last_name", "email", "phone"]
    list_editable = ["is_active"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    """Admin interface for Lead model."""
    
    list_display = ["contact", "source", "status", "score", "assigned_to", "created_at"]
    list_filter = ["source", "status", "converted", "created_at"]
    search_fields = ["contact__first_name", "contact__last_name", "contact__email"]
    readonly_fields = ["created_at", "updated_at", "converted_date"]


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    """Admin interface for Activity model."""
    
    list_display = ["title", "activity_type", "contact", "company", "user", "activity_date"]
    list_filter = ["activity_type", "activity_date"]
    search_fields = ["title", "description"]
    date_hierarchy = "activity_date"


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Admin interface for Task model."""
    
    list_display = ["title", "assigned_to", "priority", "status", "due_date", "is_completed"]
    list_filter = ["priority", "status", "is_completed", "due_date"]
    search_fields = ["title", "description"]
    list_editable = ["is_completed"]
    date_hierarchy = "due_date"


@admin.register(Pipeline)
class PipelineAdmin(admin.ModelAdmin):
    """Admin interface for Pipeline model."""
    
    list_display = ["name", "is_default", "is_active", "created_at"]
    list_filter = ["is_default", "is_active"]
    search_fields = ["name", "description"]


@admin.register(DealStage)
class DealStageAdmin(admin.ModelAdmin):
    """Admin interface for DealStage model."""
    
    list_display = ["name", "pipeline", "probability", "order", "is_won", "is_lost"]
    list_filter = ["pipeline", "is_won", "is_lost"]
    list_editable = ["order"]


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    """Admin interface for Deal model."""
    
    list_display = ["title", "contact", "company", "stage", "value", "probability", "owner"]
    list_filter = ["pipeline", "stage", "is_won", "is_lost", "created_at"]
    search_fields = ["title", "contact__first_name", "contact__last_name"]
    readonly_fields = ["created_at", "updated_at"]
