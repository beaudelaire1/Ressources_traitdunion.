"""Forms for CRM models."""

from django import forms

from crm.models import Company, Activity, Task


class CompanyForm(forms.ModelForm):
    """Form for creating and editing companies."""
    
    class Meta:
        model = Company
        fields = [
            "name", "website", "industry", "size", "phone",
            "address", "city", "state", "postal_code", "country",
            "notes", "owner",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "address": forms.Textarea(attrs={"rows": 2}),
        }


class ActivityForm(forms.ModelForm):
    """Form for creating and editing activities."""
    
    class Meta:
        model = Activity
        fields = [
            "activity_type", "title", "description", "activity_date",
            "duration", "outcome", "contact", "company",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "activity_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class TaskForm(forms.ModelForm):
    """Form for creating and editing tasks."""
    
    class Meta:
        model = Task
        fields = [
            "title", "description", "due_date", "priority", "status",
            "assigned_to", "contact", "company",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "due_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
